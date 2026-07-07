from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from fastapi import HTTPException,status
from sqlalchemy.orm import joinedload
import logging

from app.models import Shift
from app.schemas.shift_schema import ShiftCreateSchema,ShiftUpdateSchema


# configure logger
logger=logging.getLogger(__name__)


# create shift service
def create_shift_service(shift:ShiftCreateSchema,db:Session):

    # check duplicate shift name
    existing_shift=db.query(Shift).filter(
        Shift.shift_name.ilike(shift.shift_name.strip())
    ).first()

    if existing_shift:
        logger.warning(f"shift already exists : {shift.shift_name}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="shift name already exists"
        )

    # validate shift timings
    if shift.end_time<=shift.start_time:
        logger.warning(f"invalid shift timings : {shift.shift_name}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="end time must be greater than start time"
        )

    try:

        # create shift
        new_shift=Shift(
            shift_name=shift.shift_name.strip(),
            start_time=shift.start_time,
            end_time=shift.end_time,
            shift_type=shift.shift_type
        )

        db.add(new_shift)

        db.commit()

        db.refresh(new_shift)

        logger.info(f"shift created successfully : {new_shift.shift_name}")

        return new_shift

    except SQLAlchemyError as e:

        db.rollback()

        logger.error(f"database error while creating shift : {str(e)}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="failed to create shift"
        )

    except Exception as e:

        db.rollback()

        logger.error(f"unexpected error while creating shift : {str(e)}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="something went wrong"
        )



# get all shifts service
def get_all_shifts_service(db:Session,page:int=1,limit:int=10):

    # validate page
    if page<1:
        page=1

    # validate limit
    if limit<1:
        limit=10

    if limit>100:
        limit=100

    skip=(page-1)*limit

    try:

        # total shifts
        total_records=db.query(Shift).count()

        # fetch shifts
        shifts=db.query(Shift).order_by(
            Shift.id
        ).offset(
            skip
        ).limit(
            limit
        ).all()

        logger.info(f"{len(shifts)} shifts fetched successfully")

        return{
            "page":page,
            "limit":limit,
            "total_records":total_records,
            "total_pages":(total_records+limit-1)//limit,
            "shifts":shifts
        }

    except SQLAlchemyError as e:

        logger.error(f"database error while fetching shifts : {str(e)}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="failed to fetch shifts"
        )

    except Exception as e:

        logger.error(f"unexpected error while fetching shifts : {str(e)}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="something went wrong"
        ) 


# update shift service
def update_shift_service(shift_id:int,shift:ShiftUpdateSchema,db:Session):

    try:

        # fetch shift
        existing_shift=db.query(Shift).filter(
            Shift.id==shift_id
        ).first()

        # check shift exists
        if not existing_shift:
            logger.warning(f"shift not found : {shift_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="shift not found"
            )

        # get update data
        update_data=shift.model_dump(exclude_unset=True)

        # validate duplicate shift name
        if "shift_name" in update_data:

            shift_name=update_data["shift_name"].strip()

            duplicate_shift=db.query(Shift).filter(
                Shift.shift_name.ilike(shift_name),
                Shift.id!=shift_id
            ).first()

            if duplicate_shift:
                logger.warning(f"shift name already exists : {shift_name}")
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="shift name already exists"
                )

            existing_shift.shift_name=shift_name

        # validate shift timings
        start_time=update_data.get("start_time",existing_shift.start_time)
        end_time=update_data.get("end_time",existing_shift.end_time)

        if end_time<=start_time:
            logger.warning(f"invalid shift timings : {existing_shift.shift_name}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="end time must be greater than start time"
            )

        # update start time
        if "start_time" in update_data:
            existing_shift.start_time=update_data["start_time"]

        # update end time
        if "end_time" in update_data:
            existing_shift.end_time=update_data["end_time"]

        # update shift type
        if "shift_type" in update_data:
            existing_shift.shift_type=update_data["shift_type"]

        db.commit()

        db.refresh(existing_shift)

        logger.info(f"shift updated successfully : {existing_shift.shift_name}")

        return existing_shift

    except HTTPException:
        raise

    except SQLAlchemyError as e:

        db.rollback()

        logger.error(f"database error while updating shift : {str(e)}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="failed to update shift"
        )

    except Exception as e:

        db.rollback()

        logger.error(f"unexpected error while updating shift : {str(e)}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="something went wrong"
        )