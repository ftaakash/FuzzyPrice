"""
Alerting system for Slack notifications
"""

import os
import aiohttp
import asyncio
import time
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class UptimeMonitor:
    """Monitor API uptime and alert on downtime"""
    
    def __init__(self, check_interval: int = 30):
        self.check_interval = check_interval
        self.is_down = False
        self.downtime_start = None
        self.slack_webhook = os.environ.get('SLACK_WEBHOOK_URL')
        self.api_url = os.environ.get('API_HEALTH_CHECK_URL', 'http://localhost:8001/api/')
        
    async def send_slack_alert(self, message: str, level: str = 'warning'):
        """Send alert to Slack"""
        if not self.slack_webhook:
            logger.warning("SLACK_WEBHOOK_URL not set, cannot send alert")
            return
        
        emoji = '🚨' if level == 'critical' else '⚠️' if level == 'warning' else 'ℹ️'
        color = '#FF0000' if level == 'critical' else '#FFA500' if level == 'warning' else '#00FF00'
        
        payload = {
            'text': f'{emoji} FuzzyPrice API Alert',
            'attachments': [
                {
                    'color': color,
                    'text': message,
                    'footer': 'FuzzyPrice Monitoring',
                    'ts': int(time.time())
                }
            ]
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(self.slack_webhook, json=payload) as response:
                    if response.status == 200:
                        logger.info(f"Slack alert sent: {message}")
                    else:
                        logger.error(f"Failed to send Slack alert: {response.status}")
        except Exception as e:
            logger.error(f"Error sending Slack alert: {e}")
    
    async def check_health(self) -> bool:
        """Check if API is healthy"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(self.api_url, timeout=aiohttp.ClientTimeout(total=5)) as response:
                    return response.status == 200
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return False
    
    async def monitor(self):
        """Continuously monitor API health"""
        logger.info(f"Starting uptime monitor (checking every {self.check_interval}s)")
        
        while True:
            is_healthy = await self.check_health()
            
            if not is_healthy and not self.is_down:
                # API just went down
                self.is_down = True
                self.downtime_start = datetime.now()
                logger.warning("API is DOWN")
            
            elif not is_healthy and self.is_down:
                # API is still down, check if > 1 minute
                downtime_seconds = (datetime.now() - self.downtime_start).total_seconds()
                
                if downtime_seconds > 60:
                    await self.send_slack_alert(
                        f"🚨 *CRITICAL*: API has been down for {int(downtime_seconds)} seconds!\n"
                        f"Started at: {self.downtime_start.strftime('%Y-%m-%d %H:%M:%S')}\n"
                        f"URL: {self.api_url}",
                        level='critical'
                    )
            
            elif is_healthy and self.is_down:
                # API recovered
                downtime_seconds = (datetime.now() - self.downtime_start).total_seconds()
                await self.send_slack_alert(
                    f"✅ *RECOVERED*: API is back online after {int(downtime_seconds)} seconds of downtime.",
                    level='info'
                )
                self.is_down = False
                self.downtime_start = None
                logger.info("API is UP")
            
            await asyncio.sleep(self.check_interval)


# Global monitor instance
monitor = UptimeMonitor()
