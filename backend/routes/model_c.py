import logging

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    HTTPException
)

from starlette.concurrency import run_in_threadpool

from services.model_c_service import predict_ultrasound


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/model-c",
    tags=["Model C - Ultrasound Assessment"]
)

MAX_IMAGE_SIZE = 10 * 1024 * 1024


@router.get("/metadata")
def get_metadata():

    return {
        "model": "c_custom_cnn",
        "model_name": "Ultrasound CNN",
        "input_size": [224, 224, 3],
        "supported_formats": ["JPEG", "PNG"],
        "max_file_size_mb": 10,
        "threshold": 0.5,
        "explainability": "Grad-CAM",
        "validation_status": "experimental",
        "classes": {
            "0": "Not-visible",
            "1": "Visible"
        }
    }


@router.post("/predict")
async def predict_image(
    file: UploadFile = File(...)
):

    try:

        if file.content_type not in {
            "image/jpeg",
            "image/png"
        }:
            raise HTTPException(
                status_code=415,
                detail="Please upload a JPG or PNG image."
            )

        image_bytes = await file.read(
            MAX_IMAGE_SIZE + 1
        )

        if len(image_bytes) > MAX_IMAGE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="Image size must not exceed 10 MB."
            )

        if not image_bytes:
            raise HTTPException(
                status_code=400,
                detail="Uploaded image is empty."
            )

        result = await run_in_threadpool(
            predict_ultrasound,
            image_bytes
        )

        return result

    except HTTPException:
        raise

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except FileNotFoundError:

        raise HTTPException(
            status_code=503,
            detail="Ultrasound model is currently unavailable."
        )

    except Exception:

        logger.exception(
            "Model C prediction failed."
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to analyze the ultrasound image."
        )

    finally:

        await file.close()