"""
Daily Checkup Reminder Scheduler

Runs background job to check all patients and send email notifications:
1. Checkup day reminder (if today == checkup date)
2. Missed checkup alert (if today > checkup date and not completed)
3. Partial checkup notice (if BP done but not Sugar, or vice versa)
"""

import logging
from datetime import datetime

from apscheduler.schedulers.background import BackgroundScheduler
from database import HealthProfile, SessionLocal, User
from email_service import send_checkup_reminder, send_missed_checkup, send_partial_checkup

logger = logging.getLogger(__name__)


def check_and_send_notifications():
    """
    Daily job to check all patients and send appropriate email notifications
    """
    db = SessionLocal()
    today = datetime.utcnow().date()
    
    try:
        # Get all active users with health profiles
        health_profiles = db.query(HealthProfile).all()
        
        logger.info(f"🔍 Checking {len(health_profiles)} patients for checkup reminders...")
        
        for profile in health_profiles:
            # Get user details
            user = db.query(User).filter(User.id == profile.user_id).first()
            if not user or not user.is_active:
                continue
            
            # Skip if user has no email (phone-only users need SMS implementation)
            if not user.email:
                logger.info(f"⏭️ Skipping user {user.id} - no email (phone-only user)")
                continue
            
            # Skip if no checkup scheduled
            if not profile.next_checkup_date:
                continue
            
            # Determine checkup types needed
            checkups_needed = []
            if profile.has_bp:
                checkups_needed.append("Blood Pressure Check")
            if profile.has_sugar:
                checkups_needed.append("Blood Sugar Test")
            
            if not checkups_needed:
                continue
            
            # CASE 1: TODAY IS CHECKUP DAY
            if profile.next_checkup_date == today:
                # Check if partial checkup done
                if profile.has_bp and profile.has_sugar:
                    # Both checkups needed
                    if profile.bp_done and not profile.sugar_done:
                        # Partial: BP done, Sugar pending
                        send_partial_checkup(
                            name=user.name,
                            email=user.email,
                            completed="Blood Pressure Check",
                            pending=["Blood Sugar Test"]
                        )
                    elif not profile.bp_done and profile.sugar_done:
                        # Partial: Sugar done, BP pending
                        send_partial_checkup(
                            name=user.name,
                            email=user.email,
                            completed="Blood Sugar Test",
                            pending=["Blood Pressure Check"]
                        )
                    elif not profile.bp_done and not profile.sugar_done:
                        # Neither done - send reminder
                        send_checkup_reminder(
                            name=user.name,
                            email=user.email,
                            checkups=checkups_needed
                        )
                else:
                    # Only one checkup type
                    if profile.has_bp and not profile.bp_done:
                        send_checkup_reminder(
                            name=user.name,
                            email=user.email,
                            checkups=["Blood Pressure Check"]
                        )
                    elif profile.has_sugar and not profile.sugar_done:
                        send_checkup_reminder(
                            name=user.name,
                            email=user.email,
                            checkups=["Blood Sugar Test"]
                        )
            
            # CASE 2: MISSED CHECKUP (past due date)
            elif profile.next_checkup_date < today:
                # Determine what was missed
                missed_checkups = []
                if profile.has_bp and not profile.bp_done:
                    missed_checkups.append("Blood Pressure Check")
                if profile.has_sugar and not profile.sugar_done:
                    missed_checkups.append("Blood Sugar Test")
                
                if missed_checkups:
                    send_missed_checkup(
                        name=user.name,
                        email=user.email,
                        missed_date=profile.next_checkup_date.strftime("%Y-%m-%d"),
                        checkups=missed_checkups
                    )
        
        logger.info("✅ Daily checkup reminder job completed")
    
    except Exception as e:
        logger.error(f"❌ Error in daily checkup job: {str(e)}")
    
    finally:
        db.close()


def start_scheduler():
    """
    Start the background scheduler for daily checkup reminders
    
    Runs every day at 9:00 AM
    """
    scheduler = BackgroundScheduler()
    
    # Schedule daily job at 9:00 AM
    scheduler.add_job(
        check_and_send_notifications,
        trigger='cron',
        hour=9,
        minute=0,
        id='daily_checkup_reminder',
        name='Daily Checkup Reminder',
        replace_existing=True
    )
    
    # Also run immediately on startup for testing
    # Comment this out in production
    scheduler.add_job(
        check_and_send_notifications,
        id='startup_check',
        name='Startup Check'
    )
    
    scheduler.start()
    logger.info("✅ Checkup reminder scheduler started (runs daily at 9:00 AM)")
    
    return scheduler


# For manual testing
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    print("Running manual checkup notification check...")
    check_and_send_notifications()
