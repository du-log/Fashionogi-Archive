from fastapi import APIRouter, File, UploadFile, Depends, HTTPException
from sqlalchemy import select, desc
from sqlalchemy.orm import Session, joinedload, selectinload
from sqlalchemy.sql import func
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from botocore.config import Config
from database import get_db
from routers.services.service_funcs import create_notification, sync_user_titles
from routers.notifications import get_notifications, get_admin_notifications

import os
import uuid
import boto3
import models
import auth

router = APIRouter(prefix = '/api/users', tags = ['Users'])

R2_BUCKET_NAME = os.environ.get('R2_BUCKET_NAME')
R2_PUBLIC_URL = os.environ.get('R2_PUBLIC_URL')
s3_client = boto3.client(
    's3',
    endpoint_url = os.environ.get('R2_ENDPOINT_URL'),
    aws_access_key_id = os.environ.get('R2_ACCESS_KEY'),
    aws_secret_access_key = os.environ.get('R2_SECRET_ACCESS'),
    config = Config(signature_version = 's3v4'),
    region_name = 'auto'
)

class UserProfileUpdate(BaseModel):
    bio: Optional[str] = None
    server: Optional[str] = None
    guild: Optional[str] = None
    in_game_name: Optional[str] = None
    main_race: Optional[str] = None
    main_gender: Optional[str] = None
    discord_username: Optional[str] = None
    twitter_link: Optional[str] = None
    twitch_link: Optional[str] = None
    youtube_link: Optional[str] = None

class ActiveTitleSchema(BaseModel):
    name: str = 'Member'
    stat_type: str = 'default'

class UserProfileResponse(UserProfileUpdate):
    id: int
    joined: datetime
    avatar_id: Optional[str] = None
    active_title: ActiveTitleSchema

    class ConfigDict:
        from_attributes = True

class EquipTitlePayload(BaseModel):
    title_id: Optional[int] = None

@router.get('/me')
def get_user_me(current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    if not current_user:
        raise HTTPException(status_code = 401, detail = 'Unauthorized')
    current_user.last_active = func.now()
    db.commit()

    new_titles = sync_user_titles(current_user, db)
    for title in new_titles:
        create_notification(db, current_user.id, type = 'title_unlock', message = f'{title.name}')

    notif_amt = get_notifications(db = db, current_user = current_user)
    if current_user.is_admin:
        pending_amt = get_admin_notifications(db = db, current_user = current_user)
    
    return {
        'id': current_user.id,
        'username': current_user.username,
        'is_admin': current_user.is_admin,
        'avatar_id': f'{R2_PUBLIC_URL}/avatars/{current_user.avatar_id.hex}.webp' if current_user.avatar_id else None,
        'title_name': current_user.equipped_title.name if current_user.equipped_title else 'Member',
        'title_type': current_user.equipped_title.stat_type if current_user.equipped_title else 'default',
        'auth_status': current_user.auth_status,
        'email': current_user.email,
        'notif_amt': len(notif_amt),
        'pending_amt': pending_amt if current_user.is_admin else None
    }

@router.post('/me/avatar')
async def update_avatar(file: UploadFile = File(...), current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    if not current_user:
        raise HTTPException(status_code = 401, detail = 'Unauthorized')
    
    if file.content_type != 'image/webp':
        raise HTTPException(status_code = 400, detail = 'Invalid image format.')
    
    old_avatar = current_user.avatar_id
    if old_avatar:
        try:
            s3_client.delete_object(
                Bucket = R2_BUCKET_NAME,
                Key = f'avatars/{old_avatar.hex}.webp'
            )
        except Exception:
            pass

    MAX_UPLOAD_BYTES = 5 * 1024 * 1024
    for fi in file:
        img_size = fi.read()
        if len(img_size) > MAX_UPLOAD_BYTES:
            raise HTTPException(status_code = 400, detail = f'{fi.filename} exceeds the 5MB size limit.')
        await fi.seek(0)
    
    new_uuid = uuid.uuid4()
    r2_object_key = f'avatars/{new_uuid.hex}.webp'

    s3_client.upload_fileobj(
        file.file,
        R2_BUCKET_NAME,
        r2_object_key,
        ExtraArgs = {'ContentType': 'image/webp'}
    )

    current_user.avatar_id = new_uuid
    db.commit()

    return {
        'success': True,
        'message': 'Successfully updated user avatar.',
        'avatar_id': str(new_uuid)
    }

@router.get('/profiles/{username}', response_model = UserProfileResponse)
def get_public_profile(username: str, db: Session = Depends(get_db)):
    user = db.execute(select(models.User).where(models.User.username == username)).scalars().first()
    if not user:
        raise HTTPException(status_code = 404, detail = 'User not found')

    return user.profile

@router.get('/profiles/{username}/data')
def get_profile_data(username: str, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_optional_current_user)):
    target_user = db.execute(select(models.User).where(models.User.username == username)).scalars().first()
    if not target_user:
        raise HTTPException(status_code = 404, detail = 'User not found')

    following_count = len(target_user.following)
    followers_count = len(target_user.followers)
    is_following = False
    if current_user:
        is_following = current_user in target_user.followers
    
    return {
        'following_count': following_count,
        'followers_count': followers_count,
        'is_following': is_following
    }

@router.get('/profiles/{username}/connections')
def get_user_connections(username: str, db: Session = Depends(get_db)):
    target_user = db.execute(
        select(models.User).where(models.User.username == username)
    ).scalars().first()
    if not target_user:
        raise HTTPException(status_code=404, detail='User not found')

    def serialize_user(u: models.User):
        # If server/IGN/avatar live on a 1-to-1 u.profile relation, read from u.profile instead
        profile = getattr(u, 'profile', u)
        return {
            'username': u.username,
            'id': getattr(profile, 'id', u.id),
            'avatar_id': getattr(profile, 'avatar_id', None),
            'server': getattr(profile, 'server', None),
            'in_game_name': getattr(profile, 'in_game_name', None),
            'active_title': profile.active_title if profile else {'name': 'Member', 'stat_type': 'default'}
        }

    return {
        'followers': [serialize_user(u) for u in target_user.followers],
        'following': [serialize_user(u) for u in target_user.following],
    }

@router.get('/profiles/{username}/styles')
def get_user_styles(username: str, db: Session = Depends(get_db)):
    user = db.execute(select(models.User).where(models.User.username == username)).scalars().first()
    if not user:
        raise HTTPException(status_code = 404, detail = 'User not found')
    stmtOne = (
        select(models.Submission)
        .where(
            models.Submission.status == 'approved',
            models.Submission.user_id == user.id
        )
        .options(
            joinedload(models.Submission.author),
            selectinload(models.Submission.images)
        )
        .order_by(models.Submission.created_at.desc())
        .limit(10)
    )

    latest = db.execute(stmtOne).scalars().unique().all()

    resultsL = []
    for sub in latest:
        sorted_images = sorted(sub.images, key = lambda x: x.display_order)
        resultsL.append({
            'id': sub.id,
            'title': sub.title,
            'author': sub.author.username,
            'images': [f'{R2_PUBLIC_URL}/submissions/{img.image_id.hex}.webp' for img in sorted_images]
        })

    stmtTwo = (
        select(models.Submission)
        .outerjoin(models.user_favorites, models.Submission.id == models.user_favorites.c.submission_id)
        .group_by(models.Submission.id)
        .order_by(desc(func.count(models.user_favorites.c.user_id)))
        .where(
            models.Submission.status == 'approved',
            models.Submission.user_id == user.id
        )
        .options(
            selectinload(models.Submission.author),
            selectinload(models.Submission.images)
        )
        .limit(3)
    )

    submissions = db.execute(stmtTwo).scalars().unique().all()

    resultsT = []
    for sub in submissions:
        sorted_images = sorted(sub.images, key = lambda x: x.display_order)
        favorites_count = len(sub.favorited_by)
        resultsT.append({
            'id': sub.id,
            'title': sub.title,
            'author': sub.author.username,
            'images': [f'{R2_PUBLIC_URL}/submissions/{img.image_id.hex}.webp' for img in sorted_images],
            'favorites': favorites_count
        })
    
    stmtThree = (select(models.Submission).where(models.Submission.status == 'approved', models.Submission.user_id == user.id))
    total = db.execute(stmtThree).scalars().unique().all()

    stmtFour = (select(models.Submission).where(models.Submission.status != 'deleted', models.Submission.user_id == user.id))
    overall = db.execute(stmtFour).scalars().unique().all()

    total_favorites = 0
    for sub in overall:
        favorites_count = len(sub.favorited_by)
        total_favorites = total_favorites + favorites_count
    
    return {'latest': resultsL, 'top': resultsT, 'total': len(total), 'total_favorites': total_favorites}

@router.patch('/profiles/me/update', response_model = UserProfileResponse)
def update_profile(profile_data: UserProfileUpdate, current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    profile = current_user.profile
    if not profile:
        profile = models.UserProfile(id = current_user.id)
        db.add(profile)

    update_fields = profile_data.model_dump(exclude_unset = True)
    for key, value in update_fields.items():
        setattr(profile, key, value)
    
    db.commit()
    db.refresh(profile)

    return profile

@router.get('/username/check/{username}')
def check_username_availability(username: str, db: Session = Depends(get_db)):
    stmt = (
        select(models.User)
        .where(models.User.username == username)
    )
    user = db.execute(stmt).scalars().first()
    if user:
        return {'success': False, 'message': f'{username} is already taken.'}
    
    return {'success': True, 'message': f'{username} is available!'}

@router.patch('/username/update/{username}')
def update_username(username: str, current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    stmt = (
        select(models.User)
        .where(models.User.username == username)
    )
    user = db.execute(stmt).scalars().first()
    if user:
        raise HTTPException(status_code = 400, detail = 'Requested username already taken. Possible attempt to bypass through intrusive action.')

    if not current_user:
        raise HTTPException(status_code = 403, detail = 'Unauthorized action.')

    current_user.username = username
    db.commit()

    return {'message': 'Username successfully changed.', 'new_username': current_user.username}

@router.get('/email/check/{email}')
def check_email_availability(email: str, db: Session = Depends(get_db)):
    stmt = (
        select(models.User)
        .where(models.User.email == email)
    )
    user = db.execute(stmt).scalars().first()
    if user:
        return {'success': False, 'message': f'{email} is already in use.'}
    
    return {'success': True, 'message': f'{email} is not in use.'}

@router.get('/dashboard/queue')
def get_my_submissions(current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    stmt = (
        select(models.Submission)
        .where(
            models.Submission.user_id == current_user.id,
            models.Submission.status != 'deleted'
        )
        .options(
            selectinload(models.Submission.images)
        )
        .order_by(models.Submission.created_at.desc())
    )

    queue = db.execute(stmt).scalars().unique().all()

    results = []
    total_favorites = 0
    for sub in queue:
        sorted_images = sorted(sub.images, key = lambda x: x.display_order)
        favorites_count = len(sub.favorited_by)
        total_favorites = total_favorites + favorites_count

        results.append({
            'id': sub.id,
            'title': sub.title,
            'author': current_user.username,
            'images': [f'{R2_PUBLIC_URL}/submissions/{img.image_id.hex}.webp' for img in sorted_images],
            'favorites': favorites_count,
            'status': sub.status,
            'views': sub.views
        })

    return {'styles': results, 'total_favorites': total_favorites}

@router.get('/dashboard/favorites')
def get_my_favorites(current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    stmt = (
        select(models.Submission)
        .where(models.Submission.favorited_by.any(id = current_user.id))
        .options(
            joinedload(models.Submission.author),
            selectinload(models.Submission.images)
        )
        .order_by(models.Submission.created_at.desc())
    )

    favorited = db.execute(stmt).scalars().unique().all()

    results = []
    for sub in favorited:
        sorted_images = sorted(sub.images, key = lambda x: x.display_order)

        results.append({
            'id': sub.id,
            'title': sub.title,
            'author': sub.author.username,
            'images': [f'{R2_PUBLIC_URL}/submissions/{img.image_id.hex}.webp' for img in sorted_images]
        })

    return results

@router.get('/password/verify/{password}')
def verify_password(password: str, current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    if not current_user:
        raise HTTPException(status_code = 403, detail = 'Unauthorized.')
    
    if not current_user.hashed_password or not auth.verify_pw(password, current_user.hashed_password):
        raise HTTPException(status_code = 400, detail = 'Passwords do not match.')

    return {'success': True,'message': 'Password successfully verified.'}

@router.patch('/password/update/{password}')
def update_password(password: str, current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    if not current_user:
        raise HTTPException(status_code = 403, detail = 'Unauthorized.')
    
    hashed = auth.get_pw_hash(password)
    current_user.hashed_password = hashed

    db.commit()

    return {'success': True, 'message': f'User {current_user.username}, ID {current_user.id} successfully changed password.'}

@router.post('/{user_id}/follow')
def toggle_follow(user_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    if user_id == current_user.id:
        raise HTTPException(status_code = 400, detail = 'You cannot follow yourself.')

    stmt = (
        select(models.User)
        .where(models.User.id == user_id)
    )
    target_user = db.execute(stmt).scalars().first()
    if not target_user:
        raise HTTPException(status_code = 404, detail = 'User not found')

    if not current_user:
        raise HTTPException(status_code = 401, detail = 'Unauthorized, perhaps there is an error in the code')

    is_followed = current_user in target_user.followers
    if is_followed:
        target_user.followers.remove(current_user)
        followed = False
    else:
        target_user.followers.append(current_user)
        followed = True
        active_notification = db.execute(select(models.Notification).where(models.Notification.type == 'follow', models.Notification.recipient_id == target_user.id, models.Notification.actor_id == current_user.id)).scalars().first()
        if active_notification:
            active_notification.created_at = func.now()
            active_notification.is_read = False
            db.commit()
        else:
            create_notification(db = db, recipient_id = target_user.id, actor_id = current_user.id, type = 'follow')
    
    db.commit()

    return {
        'followed': followed
    }

@router.get('/me/titles')
def get_my_titles(db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    if not current_user:
        raise HTTPException(status_code = 401, detail = 'Unauthorized')
    
    approved_subs = [s for s in current_user.submissions if s.is_active and (s.status == 'approved' or s.was_approved)]
    stats = {
        'styles': len(approved_subs),
        'favorites': sum(len(s.favorited_by) for s in approved_subs),
        'views': sum(s.views or 0 for s in approved_subs),
        'followers': len(current_user.followers),
        'following': len(current_user.following)
    }

    owned_ids = {
        row.title_id for row in db.execute(
            select(models.UserTitle).where(models.UserTitle.user_id == current_user.id)
        ).scalars().all()
    }
    all_titles = db.execute(select(models.Title).order_by(models.Title.id)).scalars().all()

    new_unlocks = False
    for t in all_titles:
        if t.stat_type == 'special' or t.id in owned_ids:
            continue
        reqs = t.requirements or {}
        if reqs and all(stats.get(stat_key, 0) >= req_val for stat_key, req_val in reqs.items()):
            db.add(models.UserTitle(user_id = current_user.id, title_id = t.id))
            owned_ids.add(t.id)
            new_unlocks = True
    
    if new_unlocks:
        db.commit()

    catalog = []
    for t in all_titles:
        is_unlocked = t.id in owned_ids
        if t.stat_type in ('special', 'hybrid') and not is_unlocked:
            continue
        
        catalog.append({
            'id': t.id,
            'name': t.name,
            'description': t.description,
            'stat_type': t.stat_type,
            'requirements': t.requirements or {},
            'is_unlocked': is_unlocked
        })
    
    return {
        'equipped_title_id': current_user.equipped_title_id,
        'equipped_title': ({
            'id': current_user.equipped_title.id,
            'name': current_user.equipped_title.name,
            'stat_type': current_user.equipped_title.stat_type
        }
        if current_user.equipped_title else {
            'id': None,
            'name': 'Member',
            'stat_type': 'default'
        }),
        'stats': stats,
        'titles': catalog
    }

@router.patch('/me/title')
def equip_title(payload: EquipTitlePayload, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    if not current_user:
        raise HTTPException(status_code = 401, detail = 'Unauthorized')
    
    stmt = (
        select(models.UserTitle)
        .where(
            models.UserTitle.user_id == current_user.id,
            models.UserTitle.title_id == payload.title_id
        )
    )
    if payload.title_id is not None:
        owns_title = db.execute(stmt).scalars().first()

        if not owns_title:
            raise HTTPException(status_code = 403, detail = 'Title locked or does not exist')
    
    current_user.equipped_title_id = payload.title_id
    db.commit()
    db.refresh(current_user)

    active = current_user.equipped_title
    return {'success': True, 'equipped_title_id': current_user.equipped_title_id, 'title_name': active.name if active else 'Member', 'title_type': active.stat_type if active else 'default'}
