import time
import logging
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.job import AIProcessingJob
from app.services.gemini_service import GeminiService
from app.services.matching_service import MatchingService
from app.models.rfq import RFQ

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("RFQFlowWorker")


def process_single_job(db: Session, job: AIProcessingJob):
    logger.info(f"Processing job {job.id} of type {job.job_type}")
    job.status = "processing"
    job.started_at = datetime.now(timezone.utc)
    db.commit()

    try:
        if job.job_type == "rfq_extraction":
            raw_text = job.input_payload.get("raw_text", "")
            gemini = GeminiService()
            result = gemini.extract_rfq_data(raw_text)
            job.output_payload = result.model_dump()
            job.model_used = gemini.model_name
            job.status = "completed"
            job.completed_at = datetime.now(timezone.utc)
            db.commit()

        elif job.job_type == "product_matching":
            rfq_id = job.rfq_id
            if rfq_id:
                rfq = db.query(RFQ).filter(RFQ.id == rfq_id).first()
                if rfq:
                    matcher = MatchingService(db)
                    for line in rfq.line_items:
                        matcher.match_rfq_line_item(line, job.organization_id)
                    rfq.status = "matched"
            job.status = "completed"
            job.completed_at = datetime.now(timezone.utc)
            db.commit()

        else:
            job.status = "completed"
            job.completed_at = datetime.now(timezone.utc)
            db.commit()

        logger.info(f"Job {job.id} completed successfully")

    except Exception as e:
        logger.error(f"Error processing job {job.id}: {e}")
        job.retry_count += 1
        if job.retry_count >= job.max_retries:
            job.status = "failed"
            job.error_message = str(e)
        else:
            job.status = "pending"
        db.commit()


def run_worker_loop():
    logger.info("Starting RFQFlow AI background job queue worker...")
    while True:
        db = SessionLocal()
        try:
            # Pick next pending job
            job = db.query(AIProcessingJob).filter(
                AIProcessingJob.status == "pending"
            ).order_by(AIProcessingJob.created_at.asc()).first()

            if job:
                process_single_job(db, job)
            else:
                time.sleep(2)
        except Exception as e:
            logger.error(f"Worker iteration error: {e}")
            time.sleep(3)
        finally:
            db.close()


if __name__ == "__main__":
    run_worker_loop()
