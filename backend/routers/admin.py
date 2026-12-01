from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, selectinload
from sqlalchemy import func, select
from database import get_db
from routers.services.service_funcs import create_notification

import os
import models
import auth

router = APIRouter(prefix = '/api/admin', tags = ['Administrator'])

R2_PUBLIC_URL = os.environ.get('R2_PUBLIC_URL')

@router.get('/tags')
def admin_get_tags(current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    if not current_user or not current_user.is_admin:
        raise HTTPException(status_code = 401, detail = 'Unauthorized.')

    stmt = (
        select(models.BaseTags)
        .order_by(models.BaseTags.name.asc())
    )

    results = db.execute(stmt).scalars().all()

    return [{'id': item.id, 'name': item.name, 'is_active': item.is_active} for item in results]

@router.patch('/tags/{tag_id}/toggle')
def admin_toggle_tag(tag_id: int, current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    if not current_user or not current_user.is_admin:
        raise HTTPException(status_code = 401, detail = 'Unauthorized.')

    stmt = (
        select(models.BaseTags)
        .where(models.BaseTags.id == tag_id)
    )
    tag = db.execute(stmt).scalars().first()
    if not tag:
        raise HTTPException(status_code = 404, detail = 'Tag not found in db')
    
    tag.is_active = not tag.is_active
    db.commit()

    return {'id': tag.id, 'is_active': tag.is_active}

@router.post('/tags/add/{tag}')
def admin_add_new_tag(tag: str, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    if not current_user or not current_user.is_admin:
        raise HTTPException(status_code = 401, detail = 'Unauthorized.')

    stmt = (
        select(models.BaseTags)
        .where(models.BaseTags.name == tag)
    )
    exists = db.execute(stmt).scalars().unique().first()
    if exists:
        raise HTTPException(status_code = 400, detail = 'This tag already exists.')
    
    new_tag = models.BaseTags(
        name = tag
    )

    db.add(new_tag)
    db.commit()

    return {'success': True, 'message': f'Tag {tag} has been added to the table.'}

@router.get('/pending')
def admin_get_pending(current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    if not current_user or not current_user.is_admin:
        raise HTTPException(status_code = 401, detail = 'Unauthorized.')

    stmt = (
        select(models.Submission)
        .where(models.Submission.status == 'pending')
        .order_by(models.Submission.created_at.asc())
        .options(
            selectinload(models.Submission.author),
            selectinload(models.Submission.images),
            selectinload(models.Submission.tags),
            selectinload(models.Submission.equipment).joinedload(models.SubmissionEquipment.base_item)
        )
    )

    submissions = db.execute(stmt).scalars().unique().all()

    results = []
    for sub in submissions:
        sorted_images = sorted(sub.images, key = lambda x: x.display_order)
        equipment_data = []
        for eq in sub.equipment:
            equipment_data.append({
                'slot': eq.base_item.slot,
                'name': eq.base_item.name,
                'dyeable': eq.dyeable,
                'partA': eq.part_a,
                'partB': eq.part_b,
                'partC': eq.part_c,
                'partD': eq.part_d,
                'partE': eq.part_e,
                'partF': eq.part_f,
            })

        results.append({
            'id': sub.id,
            'title': sub.title,
            'author': sub.author.username,
            'description': sub.description,
            'gender': sub.gender,
            'race': sub.race,
            'created_at': sub.created_at,
            'equipment': equipment_data,
            'images': [f'{R2_PUBLIC_URL}/submissions/{img.image_id.hex}.webp' for img in sorted_images]
        })

    return {'items': results}

@router.patch('/pending/{sub_id}/approve')
def admin_approve_sub(sub_id: int, current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    if not current_user or not current_user.is_admin:
        raise HTTPException(status_code = 401, detail = 'Unauthorized.')

    stmt = (
        select(models.Submission)
        .where(
            models.Submission.id == sub_id,
            models.Submission.status == 'pending'
        )
    )
    submission = db.execute(stmt).scalars().first()
    if not submission:
        raise HTTPException(status_code = 404, detail = 'Submission not found.')

    submission.status = 'approved'
    if not submission.was_approved:
        submission.was_approved = True

    db.commit()

    active_notification = db.execute(select(models.Notification).where(models.Notification.recipient_id == submission.user_id, models.Notification.submission_id == submission.id)).scalars().first()
    if not active_notification:
        create_notification(db = db, recipient_id = submission.user_id, type = 'submission_approved', submission_id = submission.id, submission_title = submission.title)
    else:
        if active_notification.type == 'submission_rejected':
            active_notification.type = 'submission_approved'
        active_notification.created_at = func.now()
        active_notification.submission_title = submission.title
        active_notification.is_read = False
        db.commit()

    return {'message': 'Approved submission', 'id': submission.id, 'status': submission.status}

@router.patch('/pending/{sub_id}/reject')
def admin_reject_sub(sub_id: int, current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    if not current_user or not current_user.is_admin:
        raise HTTPException(status_code = 401, detail = 'Unauthorized.')

    stmt = (
        select(models.Submission)
        .where(
            models.Submission.id == sub_id,
            models.Submission.status == 'pending'
        )
    )
    submission = db.execute(stmt).scalars().first()
    if not submission:
        raise HTTPException(status_code = 404, detail = 'Submission not found or not in pending status.')

    submission.status = 'rejected'
    db.commit()

    active_notification = db.execute(select(models.Notification).where(models.Notification.recipient_id == submission.user_id, models.Notification.submission_id == submission.id)).scalars().first()
    if not active_notification:
        create_notification(db = db, recipient_id = submission.user_id, type = 'submission_rejected', submission_id = submission.id, submission_title = submission.title, message = submission.rejected_msg)
    else:
        if active_notification.type != 'submission_rejected':
            active_notification.type = 'submission_rejected'
        active_notification.created_at = func.now()
        active_notification.submission_title = submission.title
        active_notification.is_read = False
        db.commit()

    return {'message': 'Rejected submission', 'id': submission.id, 'status': submission.status}