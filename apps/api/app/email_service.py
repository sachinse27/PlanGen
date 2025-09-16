"""
Email notification service for long-running flashcard generation processes
"""

import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional, Dict, Any
from datetime import datetime

class EmailService:
    """Handles email notifications for completed flashcard generation"""
    
    def __init__(self):
        # Email configuration from environment variables
        self.smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = int(os.getenv('SMTP_PORT', '587'))
        self.smtp_username = os.getenv('SMTP_USERNAME', '')
        self.smtp_password = os.getenv('SMTP_PASSWORD', '')
        self.from_email = os.getenv('FROM_EMAIL', 'noreply@plangenai.com')
        self.app_url = os.getenv('APP_URL', 'http://localhost:3000')
        self.env = os.getenv('ENV', 'dev')
        
        # Check if email is configured (for dev mode, allow mock emails)
        self.is_configured = bool(self.smtp_username and self.smtp_password) or self.env == 'dev'
        
    def send_completion_notification(
        self,
        to_email: str,
        deck_info: Dict[str, Any],
        processing_time_seconds: int,
        deck_url: Optional[str] = None
    ) -> bool:
        """
        Send email notification when flashcard generation is complete
        
        Args:
            to_email: Recipient email address
            deck_info: Dictionary containing deck information
            processing_time_seconds: How long the process took
            deck_url: Direct link to view the deck
            
        Returns:
            bool: True if email was sent successfully, False otherwise
        """
        if not self.is_configured:
            print("⚠️ Email service not configured - skipping notification")
            return False
        
        # In development mode, simulate email sending without SMTP
        if self.env == 'dev' and not (self.smtp_username and self.smtp_password):
            return self._send_mock_email(to_email, deck_info, processing_time_seconds, deck_url)
            
        try:
            # Create email message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = f"🎓 Your MCAT Flashcards are Ready! ({deck_info.get('card_count', 0)} cards)"
            msg['From'] = self.from_email
            msg['To'] = to_email
            
            # Generate email content
            html_content = self._generate_completion_email_html(
                deck_info, processing_time_seconds, deck_url
            )
            text_content = self._generate_completion_email_text(
                deck_info, processing_time_seconds, deck_url
            )
            
            # Attach both HTML and text versions
            text_part = MIMEText(text_content, 'plain')
            html_part = MIMEText(html_content, 'html')
            
            msg.attach(text_part)
            msg.attach(html_part)
            
            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_username, self.smtp_password)
                server.send_message(msg)
                
            print(f"✅ Email notification sent successfully to {to_email}")
            return True
            
        except Exception as e:
            print(f"❌ Failed to send email notification: {e}")
            return False
    
    def _generate_completion_email_html(
        self, 
        deck_info: Dict[str, Any], 
        processing_time_seconds: int,
        deck_url: Optional[str] = None
    ) -> str:
        """Generate HTML email content for completion notification"""
        
        processing_time = self._format_duration(processing_time_seconds)
        card_count = deck_info.get('card_count', 0)
        title = deck_info.get('title', 'MCAT Study Deck')
        sources_count = len(deck_info.get('sources_processed', []))
        subjects = deck_info.get('summary', {}).get('subjects_covered', [])
        
        # Generate study order section
        study_order_html = ""
        if deck_info.get('study_order'):
            study_order_html = """
            <div style="background: #f8fafc; border-radius: 8px; padding: 20px; margin: 20px 0;">
                <h3 style="color: #1f2937; margin-bottom: 15px;">🎯 Recommended Study Order</h3>
                <ol style="margin: 0; padding-left: 20px;">
            """
            for item in deck_info['study_order']:
                study_order_html += f"""
                <li style="margin-bottom: 8px;">
                    <strong>{item['subject'].capitalize()}</strong> 
                    <span style="color: #6b7280;">({item['source_count']} sources)</span>
                    <br><span style="color: #6b7280; font-size: 14px;">{item['reason']}</span>
                </li>
                """
            study_order_html += "</ol></div>"
        
        # Generate subjects section
        subjects_html = ""
        if subjects:
            subjects_html = f"""
            <div style="margin: 20px 0;">
                <strong>Subjects Covered:</strong> {', '.join(subjects)}
            </div>
            """
        
        # Generate view deck button
        view_deck_button = ""
        if deck_url:
            view_deck_button = f"""
            <div style="text-align: center; margin: 30px 0;">
                <a href="{deck_url}" style="background: #3b82f6; color: white; padding: 12px 24px; text-decoration: none; border-radius: 8px; font-weight: bold; display: inline-block;">
                    📚 View Your Flashcards
                </a>
            </div>
            """
        else:
            view_deck_button = f"""
            <div style="text-align: center; margin: 30px 0;">
                <a href="{self.app_url}/dashboard" style="background: #3b82f6; color: white; padding: 12px 24px; text-decoration: none; border-radius: 8px; font-weight: bold; display: inline-block;">
                    📚 View Your Dashboard
                </a>
            </div>
            """
        
        html_content = f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Your MCAT Flashcards are Ready!</title>
        </head>
        <body style="font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; line-height: 1.6; color: #333; max-width: 600px; margin: 0 auto; padding: 20px;">
            
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; text-align: center; border-radius: 12px; margin-bottom: 30px;">
                <h1 style="margin: 0; font-size: 28px;">🎓 Your MCAT Flashcards are Ready!</h1>
                <p style="margin: 10px 0 0 0; font-size: 18px; opacity: 0.9;">Generated with AI-powered precision</p>
            </div>
            
            <div style="background: white; border: 1px solid #e5e7eb; border-radius: 12px; padding: 25px; margin-bottom: 20px;">
                <h2 style="color: #1f2937; margin-top: 0;">📊 Generation Summary</h2>
                
                <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 20px; margin: 20px 0;">
                    <div style="text-align: center; background: #dbeafe; padding: 15px; border-radius: 8px;">
                        <div style="font-size: 24px; font-weight: bold; color: #1d4ed8;">{card_count}</div>
                        <div style="color: #6b7280; font-size: 14px;">Flashcards</div>
                    </div>
                    <div style="text-align: center; background: #dcfce7; padding: 15px; border-radius: 8px;">
                        <div style="font-size: 24px; font-weight: bold; color: #16a34a;">{sources_count}</div>
                        <div style="color: #6b7280; font-size: 14px;">Sources</div>
                    </div>
                    <div style="text-align: center; background: #fef3c7; padding: 15px; border-radius: 8px;">
                        <div style="font-size: 24px; font-weight: bold; color: #d97706;">{processing_time}</div>
                        <div style="color: #6b7280; font-size: 14px;">Processing Time</div>
                    </div>
                </div>
                
                <h3 style="color: #1f2937; margin-bottom: 10px;">📚 Deck Details</h3>
                <ul style="list-style: none; padding: 0;">
                    <li style="margin-bottom: 8px;"><strong>Title:</strong> {title}</li>
                    <li style="margin-bottom: 8px;"><strong>Cards:</strong> {card_count} high-quality MCAT flashcards</li>
                    <li style="margin-bottom: 8px;"><strong>Format:</strong> Cloze deletion with hierarchical tags</li>
                    <li style="margin-bottom: 8px;"><strong>Generated:</strong> {datetime.now().strftime('%B %d, %Y at %I:%M %p')}</li>
                </ul>
                
                {subjects_html}
                {study_order_html}
            </div>
            
            {view_deck_button}
            
            <div style="background: #f3f4f6; padding: 20px; border-radius: 8px; margin: 20px 0; text-align: center;">
                <h3 style="color: #1f2937; margin-top: 0;">💡 Study Tips</h3>
                <p style="margin: 10px 0; color: #6b7280;">
                    • Review cards daily for optimal retention<br>
                    • Follow the recommended study order above<br>
                    • Use active recall and spaced repetition<br>
                    • Focus on understanding concepts, not just memorization
                </p>
            </div>
            
            <div style="text-align: center; color: #6b7280; font-size: 14px; margin-top: 30px; border-top: 1px solid #e5e7eb; padding-top: 20px;">
                <p>Generated with ❤️ by PlanGen AI</p>
                <p>Questions? Reply to this email or visit our <a href="{self.app_url}/support" style="color: #3b82f6;">support center</a></p>
            </div>
            
        </body>
        </html>
        """
        
        return html_content
    
    def _generate_completion_email_text(
        self, 
        deck_info: Dict[str, Any], 
        processing_time_seconds: int,
        deck_url: Optional[str] = None
    ) -> str:
        """Generate plain text email content for completion notification"""
        
        processing_time = self._format_duration(processing_time_seconds)
        card_count = deck_info.get('card_count', 0)
        title = deck_info.get('title', 'MCAT Study Deck')
        sources_count = len(deck_info.get('sources_processed', []))
        subjects = deck_info.get('summary', {}).get('subjects_covered', [])
        
        view_url = deck_url if deck_url else f"{self.app_url}/dashboard"
        
        text_content = f"""
🎓 Your MCAT Flashcards are Ready!

Generated with AI-powered precision

📊 GENERATION SUMMARY
===================
• Flashcards: {card_count} high-quality MCAT cards
• Sources: {sources_count} processed successfully  
• Processing Time: {processing_time}
• Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}

📚 DECK DETAILS
==============
Title: {title}
Format: Cloze deletion with hierarchical tags
Subjects: {', '.join(subjects) if subjects else 'Mixed MCAT subjects'}

🎯 RECOMMENDED STUDY ORDER
========================
"""
        
        if deck_info.get('study_order'):
            for i, item in enumerate(deck_info['study_order'], 1):
                text_content += f"{i}. {item['subject'].capitalize()} ({item['source_count']} sources)\n   {item['reason']}\n\n"
        
        text_content += f"""
💡 STUDY TIPS
============
• Review cards daily for optimal retention
• Follow the recommended study order above
• Use active recall and spaced repetition
• Focus on understanding concepts, not just memorization

📚 VIEW YOUR FLASHCARDS
=====================
{view_url}

---
Generated with ❤️ by PlanGen AI
Questions? Reply to this email or visit {self.app_url}/support
        """
        
        return text_content.strip()
    
    def _format_duration(self, seconds: int) -> str:
        """Format duration in seconds to human-readable string"""
        if seconds < 60:
            return f"{seconds}s"
        elif seconds < 3600:
            minutes = seconds // 60
            remaining_seconds = seconds % 60
            return f"{minutes}m {remaining_seconds}s" if remaining_seconds > 0 else f"{minutes}m"
        else:
            hours = seconds // 3600
            remaining_minutes = (seconds % 3600) // 60
            return f"{hours}h {remaining_minutes}m" if remaining_minutes > 0 else f"{hours}h"
    
    def _send_mock_email(
        self,
        to_email: str,
        deck_info: Dict[str, Any],
        processing_time_seconds: int,
        deck_url: Optional[str] = None
    ) -> bool:
        """Mock email sending for development environment"""
        try:
            # Generate email content for logging
            text_content = self._generate_completion_email_text(
                deck_info, processing_time_seconds, deck_url
            )
            
            # Save email to a file for development inspection
            import tempfile
            import os
            
            # Create temp directory if it doesn't exist
            temp_dir = os.path.join(tempfile.gettempdir(), 'plangenai_emails')
            os.makedirs(temp_dir, exist_ok=True)
            
            # Generate filename with timestamp
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"email_{timestamp}_{to_email.replace('@', '_at_')}.txt"
            filepath = os.path.join(temp_dir, filename)
            
            # Write email content to file
            with open(filepath, 'w') as f:
                f.write(f"=== MOCK EMAIL NOTIFICATION ===\n")
                f.write(f"To: {to_email}\n")
                f.write(f"From: {self.from_email}\n")
                f.write(f"Subject: 🎓 Your MCAT Flashcards are Ready! ({deck_info.get('card_count', 0)} cards)\n")
                f.write(f"Generated: {datetime.now().isoformat()}\n")
                f.write(f"Processing Time: {processing_time_seconds}s\n")
                f.write(f"=== EMAIL CONTENT ===\n\n")
                f.write(text_content)
            
            print(f"📧 [DEV MODE] Mock email notification saved to: {filepath}")
            print(f"✅ Email notification would be sent to: {to_email}")
            print(f"📊 Deck: {deck_info.get('title', 'N/A')} with {deck_info.get('card_count', 0)} cards")
            print(f"⏱️ Processing time: {self._format_duration(processing_time_seconds)}")
            
            return True
            
        except Exception as e:
            print(f"❌ Failed to create mock email notification: {e}")
            return False

# Global email service instance
email_service = EmailService()