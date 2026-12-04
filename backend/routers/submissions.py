from fastapi import APIRouter, File, UploadFile, Form, Depends, HTTPException, Query, status
from botocore.config import Config
from pydantic import BaseModel
from typing import List, Optional
from sqlalchemy import and_, select, func, desc, delete
from sqlalchemy.orm import Session, joinedload, selectinload
from datetime import datetime, timedelta, timezone
from database import get_db
from routers.services.service_funcs import parse_rgb_to_hex

import os
import uuid
import json
import boto3
import models
import auth

router = APIRouter(prefix = '/api/submissions', tags = ['Submissions'])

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

# For upload_submission
class EquipmentPayload(BaseModel):
    slot: str
    name: str
    dyeable: bool
    partA: Optional[str] = None
    partB: Optional[str] = None
    partC: Optional[str] = None
    partD: Optional[str] = None
    partE: Optional[str] = None
    partF: Optional[str] = None

@router.post('')
async def upload_submission(
    title: str = Form(...),
    description: Optional[str] = Form(None),
    gender: str = Form(...),
    race: str = Form(...),
    tags: str = Form(...),
    equipment: str = Form(...),
    files: List[UploadFile] = File(...),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    if not current_user:
        raise HTTPException(status_code = 401, detail = 'Unauthorized')

    twenty_four_hr_ago = datetime.now(timezone.utc) - timedelta(hours = 24)
    recent_subs_count = db.query(models.Submission).filter(
        models.Submission.user_id == current_user.id,
        models.Submission.created_at >= twenty_four_hr_ago
    ).count()
    if recent_subs_count >= 7:
        raise HTTPException(status_code = status.HTTP_429_TOO_MANY_REQUESTS, detail = 'You have reached the limit of 7 submissions per 24 hours. Please try again later.')
    
    # Parsing data
    parsed_tags: List[str] = json.loads(tags)
    raw_equipment = json.loads(equipment)
    parsed_equipment: List[EquipmentPayload] = [EquipmentPayload(**item) for item in raw_equipment]

    new_submission = models.Submission(
        user_id = current_user.id,
        title = title,
        description = description,
        gender = gender,
        race = race,
        status = 'pending'
    )
    db.add(new_submission)
    db.flush()

    for tag_name in parsed_tags:
        tag_obj = db.query(models.Tag).filter(models.Tag.name == tag_name).first()
        if not tag_obj:
            tag_obj = models.Tag(name = tag_name)
            db.add(tag_obj)
            db.flush()
        new_submission.tags.append(tag_obj)

    for eq in parsed_equipment:
        base_item = db.query(models.BaseEquipment).filter(
            models.BaseEquipment.name == eq.name,
            models.BaseEquipment.slot == eq.slot
        ).first()

        if not base_item:
            base_item = models.BaseEquipment(name = eq.name, slot = eq.slot)
            db.add(base_item)
            db.flush()

        part_a_rgb, part_a_hex = parse_rgb_to_hex(eq.partA)
        part_b_rgb, part_b_hex = parse_rgb_to_hex(eq.partB)
        part_c_rgb, part_c_hex = parse_rgb_to_hex(eq.partC)
        part_d_rgb, part_d_hex = parse_rgb_to_hex(eq.partD)
        part_e_rgb, part_e_hex = parse_rgb_to_hex(eq.partE)
        part_f_rgb, part_f_hex = parse_rgb_to_hex(eq.partF)

        sub_eq = models.SubmissionEquipment(
            submission_id = new_submission.id,
            base_equipment_id = base_item.id,
            dyeable = eq.dyeable,
            part_a = part_a_hex,
            part_a_rgb = part_a_rgb,
            part_b = part_b_hex,
            part_b_rgb = part_b_rgb,
            part_c = part_c_hex,
            part_c_rgb = part_c_rgb,
            part_d = part_d_hex,
            part_d_rgb = part_d_rgb,
            part_e = part_e_hex,
            part_e_rgb = part_e_rgb,
            part_f = part_f_hex,
            part_f_rgb = part_f_rgb,
        )
        db.add(sub_eq)
    
    for index, file in enumerate(files):
        image_uuid = uuid.uuid4()
        r2_object_key = f'submissions/{image_uuid.hex}.webp'

        s3_client.upload_fileobj(
            file.file,
            R2_BUCKET_NAME,
            r2_object_key,
            ExtraArgs={'ContentType': 'image/webp'}
        )

        new_image = models.SubmissionImage(
            image_id = image_uuid,
            submission_id = new_submission.id,
            display_order = index
        )
        db.add(new_image)

    try:
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code = 500, detail = f'Database commit failed: {str(e)}')

    return {'message': 'Upload successful', 'success': True, 'submission_id': new_submission.id}

@router.get('/latest')
def get_latest_ten(db: Session = Depends(get_db)):
    stmt = (
        select(models.Submission)
        .where(
            models.Submission.status == 'approved',
            models.Submission.is_active == True
        )
        .options(
            joinedload(models.Submission.author),
            selectinload(models.Submission.images)
        )
        .order_by(models.Submission.created_at.desc())
        .limit(10)
    )

    submissions = db.execute(stmt).scalars().unique().all()

    results = []
    for sub in submissions:
        sorted_images = sorted(sub.images, key = lambda x: x.display_order)
        favorites_count = len(sub.favorited_by)
        results.append({
            'id': sub.id,
            'title': sub.title,
            'author': sub.author.username,
            #'images': [f'/uploads/submissions/{img.image_id.hex}.webp' for img in sorted_images],
            'images': [f'{R2_PUBLIC_URL}/submissions/{img.image_id.hex}.webp' for img in sorted_images],
            'favorites': favorites_count,
            'views': sub.views
        })
    
    return results

@router.get('/top')
def get_top_five(db: Session = Depends(get_db)):
    stmt = (
        select(models.Submission)
        .outerjoin(models.user_favorites, models.Submission.id == models.user_favorites.c.submission_id)
        .group_by(models.Submission.id)
        .order_by(desc(func.count(models.user_favorites.c.user_id)))
        .where(
            models.Submission.status == 'approved',
            models.Submission.is_active == True
        )
        .options(
            selectinload(models.Submission.author),
            selectinload(models.Submission.images)
        )
        .limit(5)
    )

    submissions = db.execute(stmt).scalars().unique().all()

    results = []
    for sub in submissions:
        sorted_images = sorted(sub.images, key = lambda x: x.display_order)
        favorites_count = len(sub.favorited_by)
        results.append({
            'id': sub.id,
            'title': sub.title,
            'author': sub.author.username,
            #'images': [f'/uploads/submissions/{img.image_id.hex}.webp' for img in sorted_images],
            'images': [f'{R2_PUBLIC_URL}/submissions/{img.image_id.hex}.webp' for img in sorted_images],
            'favorites': favorites_count,
            'views': sub.views
        })
    
    return results

@router.get('/amount')
def get_submissions_amount(db: Session = Depends(get_db)):
    stmt = (
        select(models.Submission.id)
        .where(
            models.Submission.status == 'approved',
            models.Submission.is_active == True
        )
    )

    submissions = db.execute(stmt).scalars().unique().all()

    return {'total_submissions': len(submissions)}

@router.get('')
def get_submission_gallery(
    title: Optional[str] = None,
    username: Optional[str] = None,
    tag: Optional[str] = None,
    gender: Optional[str] = None,
    race: Optional[str] = None,
    headgear: Optional[str] = None,
    body: Optional[str] = None,
    gloves: Optional[str] = None,
    shoes: Optional[str] = None,
    back: Optional[str] = None,
    tail: Optional[str] = None,
    face: Optional[str] = None,
    accessory: Optional[str] = None,
    sort_by: str = Query('newest', alias='sortBy'),
    page: int = Query(1, ge = 1),
    limit: int = Query(15, ge = 1, le = 50),
    db: Session = Depends(get_db)
):
    stmt = (
        select(models.Submission)
        .where(
            models.Submission.status == 'approved',
            models.Submission.is_active == True
        )
        .options(
            selectinload(models.Submission.author),
            selectinload(models.Submission.images),
            selectinload(models.Submission.tags)
        )
    )

    if title:
        stmt = stmt.where(models.Submission.title.ilike(f'%{title}%'))
    
    if username:
        stmt = stmt.join(models.User).where(models.User.username.ilike(f'{username}'))

    if tag:
        stmt = stmt.where(models.Submission.tags.any(models.Tag.name.ilike(f'{tag}')))

    if gender:
        stmt = stmt.where(models.Submission.gender == gender)
    
    if race:
        stmt = stmt.where(models.Submission.race == race)

    if headgear:
        stmt = stmt.where(models.Submission.equipment.any(
            models.SubmissionEquipment.base_item.has(
                and_(
                    models.BaseEquipment.slot == 'headgear',
                    models.BaseEquipment.name.ilike(f'{headgear}')
                )
            )
        ))

    if body:
            stmt = stmt.where(models.Submission.equipment.any(
                models.SubmissionEquipment.base_item.has(
                    and_(
                        models.BaseEquipment.slot == 'body',
                        models.BaseEquipment.name.ilike(f'{body}')
                    )
                )
            ))

    if gloves:
            stmt = stmt.where(models.Submission.equipment.any(
                models.SubmissionEquipment.base_item.has(
                    and_(
                        models.BaseEquipment.slot == 'gloves',
                        models.BaseEquipment.name.ilike(f'{gloves}')
                    )
                )
            ))

    if shoes:
            stmt = stmt.where(models.Submission.equipment.any(
                models.SubmissionEquipment.base_item.has(
                    and_(
                        models.BaseEquipment.slot == 'shoes',
                        models.BaseEquipment.name.ilike(f'{shoes}')
                    )
                )
            ))

    if back:
            stmt = stmt.where(models.Submission.equipment.any(
                models.SubmissionEquipment.base_item.has(
                    and_(
                        models.BaseEquipment.slot == 'back',
                        models.BaseEquipment.name.ilike(f'{back}')
                    )
                )
            ))

    if tail:
            stmt = stmt.where(models.Submission.equipment.any(
                models.SubmissionEquipment.base_item.has(
                    and_(
                        models.BaseEquipment.slot == 'tail',
                        models.BaseEquipment.name.ilike(f'{tail}')
                    )
                )
            ))

    if face:
            stmt = stmt.where(models.Submission.equipment.any(
                models.SubmissionEquipment.base_item.has(
                    and_(
                        models.BaseEquipment.slot == 'face',
                        models.BaseEquipment.name.ilike(f'{face}')
                    )
                )
            ))

    if accessory:
            stmt = stmt.where(models.Submission.equipment.any(
                models.SubmissionEquipment.base_item.has(
                    and_(
                        models.BaseEquipment.slot == 'accessory',
                        models.BaseEquipment.name.ilike(f'{accessory}')
                    )
                )
            ))

    if sort_by == 'oldest':
        stmt = stmt.order_by(models.Submission.created_at.asc())
    elif sort_by == 'favorites':
        stmt = (
            stmt.outerjoin(models.user_favorites, models.Submission.id == models.user_favorites.c.submission_id)
            .group_by(models.Submission.id)
            .order_by(desc(func.count(models.user_favorites.c.user_id)), models.Submission.created_at.desc())
        )
    else:
        stmt = stmt.order_by(models.Submission.created_at.desc())
    
    count = select(func.count()).select_from(stmt.subquery())
    total_items = db.execute(count).scalar()

    total_pages = (total_items + limit - 1) // limit if total_items > 0 else 1

    offset = (page - 1) * limit
    stmt = stmt.offset(offset).limit(limit)

    submissions = db.execute(stmt).scalars().unique().all()

    results = []
    for sub in submissions:
        sorted_images = sorted(sub.images, key = lambda x: x.display_order)
        favorites_count = len(sub.favorited_by)
        results.append({
            'id': sub.id,
            'title': sub.title,
            'author': sub.author.username,
            #'images': [f'/uploads/submissions/{img.image_id.hex}.webp' for img in sorted_images],
            'images': [f'{R2_PUBLIC_URL}/submissions/{img.image_id.hex}.webp' for img in sorted_images],
            'favorites': favorites_count,
            'views': sub.views
        })
    
    return {
        'items': results,
        'total_pages': total_pages,
        'current_page': page or 1,
        'total_items': total_items
    }

@router.get('/id/{submission_id}')
def get_submission(submission_id: int, db: Session = Depends(get_db), current_user: models.User | None = Depends(auth.get_optional_current_user)):
    stmt = (
        select(models.Submission)
        .where(
            models.Submission.id == submission_id,
            models.Submission.is_active == True
        )
        .options(
            joinedload(models.Submission.author),
            selectinload(models.Submission.images),
            selectinload(models.Submission.tags),
            selectinload(models.Submission.equipment).joinedload(models.SubmissionEquipment.base_item),
            selectinload(models.Submission.favorited_by)
            #selectinload(models.Submission.in_collections)
        )
    )

    sub = db.execute(stmt).scalars().first()
    if not sub:
        raise HTTPException(status_code = 404, detail = 'Submission not found.')

    if sub.status == 'pending':
        if not current_user:
            raise HTTPException(status_code = 404, detail = 'Submission not found.')
        
        if not current_user.is_admin and current_user.id != sub.user_id:
            raise HTTPException(status_code = 404, detail = 'Submission not found.')

    sorted_images = sorted(sub.images, key=lambda x: x.display_order)

    favorites_count = len(sub.favorited_by)
    is_favorited = False
    if current_user:
        is_favorited = current_user in sub.favorited_by
    
    equipment_data = []
    for eq in sub.equipment:
        equipment_data.append({
            'slot': eq.base_item.slot,
            'name': eq.base_item.name,
            'dyeable': eq.dyeable,
            'partA': eq.part_a,
            'partA_RGB': eq.part_a_rgb,
            'partB': eq.part_b,
            'partB_RGB': eq.part_b_rgb,
            'partC': eq.part_c,
            'partC_RGB': eq.part_c_rgb,
            'partD': eq.part_d,
            'partD_RGB': eq.part_d_rgb,
            'partE': eq.part_e,
            'partE_RGB': eq.part_e_rgb,
            'partF': eq.part_f,
            'partF_RGB': eq.part_f_rgb,
        })

    if not current_user or current_user.id != sub.user_id:
        if sub.status == 'approved':
            sub.views = sub.views + 1
            db.commit()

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
        'id': sub.id,
        'title': sub.title,
        'description': sub.description,
        'gender': sub.gender,
        'race': sub.race,
        'author': sub.author.username,
        'created_at': sub.created_at,
        'status': sub.status,
        'tags': [tag.name for tag in sub.tags],
        #'images': [f'/uploads/submissions/{img.image_id.hex}.webp' for img in sorted_images],
        'images': [f'{R2_PUBLIC_URL}/submissions/{img.image_id.hex}.webp' for img in sorted_images],
        'equipment': equipment_data,
        'favorites_count': favorites_count,
        'is_favorited': is_favorited,
        'author_initial_data': serialize_user(sub.author)
    }

@router.get('/edit/{id}')
def get_submission_to_edit(id: int, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    stmt = (
        select(models.Submission)
        .where(models.Submission.id == id)
        .options(
            selectinload(models.Submission.tags),
            selectinload(models.Submission.equipment).joinedload(models.SubmissionEquipment.base_item)
        )
    )

    sub = db.execute(stmt).scalars().unique().first()
    if not sub:
        raise HTTPException(status_code = 404, detail = 'Submission not found')

    if not current_user:
        raise HTTPException(status_code = 401, detail = 'Unauthorized')
    
    if current_user.id != sub.user_id:
        raise HTTPException(status_code = 401, detail = 'Unauthorized')
    
    equipment_data = []
    for eq in sub.equipment:
        equipment_data.append({
            'slot': eq.base_item.slot,
            'name': eq.base_item.name,
            'dyeable': eq.dyeable,
            'partA': eq.part_a_rgb,
            'partB': eq.part_b_rgb,
            'partC': eq.part_c_rgb,
            'partD': eq.part_d_rgb,
            'partE': eq.part_e_rgb,
            'partF': eq.part_f_rgb,
        })

    return {
        'title': sub.title,
        'description': sub.description,
        'gender': sub.gender,
        'race': sub.race,
        'tags': [tag.name for tag in sub.tags],
        'equipment': equipment_data
    }

@router.patch('/update/{id}')
def update_submission(
    id: int,
    title: str = Form(...),
    description: str = Form(...),
    gender: str = Form(...),
    race: str = Form(...),
    tags: str = Form(...),
    equipment: str = Form(...),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    stmt = (
        select(models.Submission)
        .where(models.Submission.id == id)
        .options(
            selectinload(models.Submission.tags),
            selectinload(models.Submission.equipment).joinedload(models.SubmissionEquipment.base_item)
        )
    )
    sub = db.execute(stmt).scalars().unique().first()
    if not sub:
        raise HTTPException(status_code = 404, detail = 'Submission not found')

    if not current_user or current_user.id != sub.user_id:
        raise HTTPException(status_code = 401, detail = 'Unauthorized')
    
    try:
        if sub.title != title:
            sub.title = title
        
        if sub.description != description:
            sub.description = description

        if sub.gender != gender:
            sub.gender = gender

        if sub.race != race:
            sub.race = race

        parsed_tags = json.loads(tags)
        raw_equipment = json.loads(equipment)
        parsed_equipment: List[EquipmentPayload] = [EquipmentPayload(**item) for item in raw_equipment]

        new_tags = []
        for tag_name in parsed_tags:
            tag_obj = db.execute(select(models.Tag).where(models.Tag.name == tag_name)).scalars().first()
            if not tag_obj:
                tag_obj = models.Tag(name = tag_name)
                db.add(tag_obj)
                db.flush()
            new_tags.append(tag_obj)
        sub.tags = new_tags

        db.execute(delete(models.SubmissionEquipment).where(models.SubmissionEquipment.submission_id == id))
        db.flush()

        for eq in parsed_equipment:
            base_item = db.execute(select(models.BaseEquipment).where(
                models.BaseEquipment.name == eq.name,
                models.BaseEquipment.slot == eq.slot
            )).scalars().first()
            if not base_item:
                base_item = models.BaseEquipment(name = eq.name, slot = eq.slot)
                db.add(base_item)
                db.flush()

            part_a_rgb, part_a_hex = parse_rgb_to_hex(eq.partA)
            part_b_rgb, part_b_hex = parse_rgb_to_hex(eq.partB)
            part_c_rgb, part_c_hex = parse_rgb_to_hex(eq.partC)
            part_d_rgb, part_d_hex = parse_rgb_to_hex(eq.partD)
            part_e_rgb, part_e_hex = parse_rgb_to_hex(eq.partE)
            part_f_rgb, part_f_hex = parse_rgb_to_hex(eq.partF)

            sub_eq = models.SubmissionEquipment(
                submission_id = sub.id,
                base_equipment_id = base_item.id,
                dyeable = eq.dyeable,
                part_a = part_a_hex,
                part_a_rgb = part_a_rgb,
                part_b = part_b_hex,
                part_b_rgb = part_b_rgb,
                part_c = part_c_hex,
                part_c_rgb = part_c_rgb,
                part_d = part_d_hex,
                part_d_rgb = part_d_rgb,
                part_e = part_e_hex,
                part_e_rgb = part_e_rgb,
                part_f = part_f_hex,
                part_f_rgb = part_f_rgb,
            )
            db.add(sub_eq)

        if sub.status != 'pending':
            sub.status = 'pending'
        sub.updated_at = func.now()

        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code = 500, detail = f'Submission update failed: {str(e)}')
    
    return {'success': True, 'message': 'Updated submission'}

@router.patch('/delete/{id}')
def softdelete_submission(id: int, current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    stmt = (
        select(models.Submission)
        .where(models.Submission.id == id)
    )
    sub = db.execute(stmt).scalars().first()
    if not sub:
        raise HTTPException(status_code = 404, detail = 'Submission not found')
    
    if not current_user or current_user.id != sub.user_id:
        raise HTTPException(status_code = 401, detail = 'Unauthorized')

    try:
        sub.status = 'deleted'
        sub.is_active = False
        sub.updated_at = func.now()

        db.commit()
        return {'success': True, 'message': f'Submission {str(id)} titled {sub.title} has been deleted'}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code = 500, detail = f'Could not delete the submission: {str(e)}')

@router.patch('/unlist/{id}')
def unlist_submission(id: int, current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    stmt = (
        select(models.Submission)
        .where(models.Submission.id == id)
    )
    sub = db.execute(stmt).scalars().first()
    if not sub:
        raise HTTPException(status_code = 404, detail = 'Submission not found')
    
    if not current_user or current_user.id != sub.user_id:
        raise HTTPException(status_code = 401, detail = 'Unauthorized')
    
    try:
        sub.status = 'unlisted'
        sub.updated_at = func.now()

        db.commit()
        return {'success': True, 'message': f'Submission {str(id)} titled {sub.title} has been unlisted'}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code = 500, detail = f'Could not unlist the submission: {str(e)}')

@router.patch('/relist/{id}')
def relist_submission(id: int, current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    stmt = (
        select(models.Submission)
        .where(models.Submission.id == id)
    )
    sub = db.execute(stmt).scalars().first()
    if not sub:
        raise HTTPException(status_code = 404, detail = 'Submission not found')
    
    if not current_user or current_user.id != sub.user_id:
        raise HTTPException(status_code = 401, detail = 'Unauthorized')
    
    try:
        sub.status = 'pending'
        sub.updated_at = func.now()

        db.commit()
        return {'success': True, 'message': f'Submission {str(id)} titled {sub.title} has been relisted'}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code = 500, detail = f'Could not relist the submission: {str(e)}')

@router.post('/id/{submission_id}/favorite')
def toggle_favorite(submission_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    stmt = (
        select(models.Submission)
        .where(models.Submission.id == submission_id)
    )
    sub = db.execute(stmt).scalars().first()
    if not sub:
        raise HTTPException(status_code = 404, detail = 'Submission not found')

    if not current_user:
        raise HTTPException(status_code = 401, detail = 'Unauthorized, perhaps there is an error in the code')

    is_favorited = current_user in sub.favorited_by
    if is_favorited:
        sub.favorited_by.remove(current_user)
        favorited = False
    else:
        sub.favorited_by.append(current_user)
        favorited = True
    
    db.commit()

    total_favorites = len(sub.favorited_by)

    return {
        'favorited': favorited,
        'favorites_count': total_favorites
    }