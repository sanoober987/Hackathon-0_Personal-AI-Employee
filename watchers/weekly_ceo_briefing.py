"""
Weekly CEO Briefing Generator

Generates comprehensive weekly business audit covering:
- Revenue analysis (from Odoo/accounting)
- Task completion review
- Bottleneck analysis
- Subscription audit
- Social media performance
- Proactive suggestions

Usage:
    python weekly_ceo_briefing.py /path/to/vault
"""

import sys
import os
import json
import logging
from pathlib import Path
from datetime import datetime, timedelta
from collections import defaultdict

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('CEOBriefing')


class WeeklyBriefingGenerator:
    """Generates weekly CEO briefing from vault data."""
    
    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path)
        self.accounting_path = self.vault_path / 'Accounting'
        self.done_path = self.vault_path / 'Done'
        self.needs_action_path = self.vault_path / 'Needs_Action'
        self.briefings_path = self.vault_path / 'Briefings'
        self.business_goals_path = self.vault_path / 'Business_Goals.md'
        
        # Ensure briefings folder exists
        self.briefings_path.mkdir(parents=True, exist_ok=True)
    
    def get_date_range(self) -> tuple:
        """Get current week's date range (Sunday to Saturday)."""
        today = datetime.now()
        # Get last Sunday
        days_since_sunday = today.weekday() + 1
        week_start = today - timedelta(days=days_since_sunday)
        week_start = week_start.replace(hour=0, minute=0, second=0, microsecond=0)
        week_end = week_start + timedelta(days=6, hours=23, minutes=59, seconds=59)
        
        return week_start, week_end
    
    def analyze_revenue(self) -> dict:
        """Analyze revenue from accounting data."""
        revenue_data = {
            'this_week': 0,
            'mtd': 0,
            'invoice_count': 0,
            'paid_count': 0,
            'pending_count': 0,
            'transactions': []
        }
        
        # Look for transaction files in Accounting folder
        if self.accounting_path.exists():
            for file in self.accounting_path.glob('*.md'):
                try:
                    content = file.read_text()
                    
                    # Parse amount from file
                    if 'amount:' in content:
                        for line in content.split('\n'):
                            if 'amount:' in line:
                                try:
                                    amount = float(line.split(':')[1].strip())
                                    revenue_data['this_week'] += amount
                                    revenue_data['mtd'] += amount
                                    revenue_data['invoice_count'] += 1
                                except:
                                    pass
                except Exception as e:
                    logger.debug(f"Error reading {file}: {e}")
        
        # Try to get data from Odoo if available
        try:
            # This would call Odoo MCP server in production
            logger.info("Revenue analysis complete")
        except Exception as e:
            logger.debug(f"Odoo integration not available: {e}")
        
        return revenue_data
    
    def analyze_completed_tasks(self) -> dict:
        """Analyze completed tasks from Done folder."""
        tasks = {
            'total': 0,
            'by_category': defaultdict(int),
            'by_source': defaultdict(int),
            'tasks': []
        }
        
        week_start, _ = self.get_date_range()
        
        if self.done_path.exists():
            for file in self.done_path.glob('*.md'):
                try:
                    content = file.read_text()
                    
                    # Check if done this week
                    file_mtime = datetime.fromtimestamp(file.stat().st_mtime)
                    if file_mtime >= week_start:
                        tasks['total'] += 1
                        
                        # Categorize by type
                        if 'type: email' in content:
                            tasks['by_category']['email'] += 1
                            tasks['by_source']['gmail'] += 1
                        elif 'type: facebook' in content:
                            tasks['by_category']['social_media'] += 1
                            tasks['by_source']['facebook'] += 1
                        elif 'type: instagram' in content:
                            tasks['by_category']['social_media'] += 1
                            tasks['by_source']['instagram'] += 1
                        elif 'type: linkedin' in content:
                            tasks['by_category']['social_media'] += 1
                            tasks['by_source']['linkedin'] += 1
                        elif 'type: file_drop' in content:
                            tasks['by_category']['file_processing'] += 1
                            tasks['by_source']['filesystem'] += 1
                        elif 'type: whatsapp' in content:
                            tasks['by_category']['messaging'] += 1
                            tasks['by_source']['whatsapp'] += 1
                        else:
                            tasks['by_category']['other'] += 1
                        
                        tasks['tasks'].append({
                            'file': file.name,
                            'completed': file_mtime.isoformat()
                        })
                except Exception as e:
                    logger.debug(f"Error reading {file}: {e}")
        
        return tasks
    
    def analyze_bottlenecks(self) -> dict:
        """Analyze bottlenecks from pending and old tasks."""
        bottlenecks = {
            'stuck_items': [],
            'recurring_issues': [],
            'avg_completion_time': 'N/A'
        }
        
        # Check Needs_Action for old items
        if self.needs_action_path.exists():
            now = datetime.now()
            for file in self.needs_action_path.glob('*.md'):
                file_mtime = datetime.fromtimestamp(file.stat().st_mtime)
                age_hours = (now - file_mtime).total_seconds() / 3600
                
                if age_hours > 48:  # Older than 48 hours
                    bottlenecks['stuck_items'].append({
                        'file': file.name,
                        'age_hours': round(age_hours, 1),
                        'severity': 'high' if age_hours > 72 else 'medium'
                    })
        
        return bottlenecks
    
    def audit_subscriptions(self) -> dict:
        """Audit subscriptions and recurring costs."""
        audit = {
            'subscriptions_found': [],
            'unused_services': [],
            'total_monthly_cost': 0,
            'recommendations': []
        }
        
        # Look for subscription patterns in transactions
        subscription_patterns = {
            'netflix': {'name': 'Netflix', 'estimated': 15.99},
            'spotify': {'name': 'Spotify', 'estimated': 9.99},
            'adobe': {'name': 'Adobe Creative Cloud', 'estimated': 54.99},
            'notion': {'name': 'Notion', 'estimated': 8.00},
            'slack': {'name': 'Slack', 'estimated': 7.25},
            'zoom': {'name': 'Zoom', 'estimated': 14.99},
            'github': {'name': 'GitHub', 'estimated': 4.00},
            'aws': {'name': 'Amazon Web Services', 'estimated': 0},
            'google cloud': {'name': 'Google Cloud', 'estimated': 0},
            'microsoft': {'name': 'Microsoft 365', 'estimated': 12.99}
        }
        
        if self.accounting_path.exists():
            for file in self.accounting_path.glob('*.md'):
                try:
                    content = file.read_text().lower()
                    for pattern, info in subscription_patterns.items():
                        if pattern in content:
                            audit['subscriptions_found'].append(info['name'])
                            audit['total_monthly_cost'] += info['estimated']
                except:
                    pass
        
        # Remove duplicates
        audit['subscriptions_found'] = list(set(audit['subscriptions_found']))
        
        # Add recommendations
        if audit['total_monthly_cost'] > 100:
            audit['recommendations'].append(
                f"Monthly subscription costs (${audit['total_monthly_cost']:.2f}) are high. Review unused services."
            )
        
        return audit
    
    def analyze_social_media(self) -> dict:
        """Analyze social media activity."""
        social = {
            'facebook': {'posts': 0, 'status': 'Needs review'},
            'instagram': {'posts': 0, 'status': 'Needs review'},
            'twitter': {'posts': 0, 'status': 'Needs review'},
            'linkedin': {'posts': 0, 'status': 'Needs review'}
        }
        
        # Count posts from Done folder
        week_start, _ = self.get_date_range()
        
        if self.done_path.exists():
            for file in self.done_path.glob('*.md'):
                try:
                    content = file.read_text()
                    file_mtime = datetime.fromtimestamp(file.stat().st_mtime)
                    
                    if file_mtime >= week_start:
                        if 'facebook' in content.lower():
                            social['facebook']['posts'] += 1
                        if 'instagram' in content.lower():
                            social['instagram']['posts'] += 1
                        if 'twitter' in content.lower():
                            social['twitter']['posts'] += 1
                        if 'linkedin' in content.lower():
                            social['linkedin']['posts'] += 1
                except:
                    pass
        
        return social
    
    def get_business_goals(self) -> dict:
        """Read business goals from Business_Goals.md."""
        goals = {
            'revenue_target': 'Not set',
            'current_mtd': 0,
            'active_projects': [],
            'kpi_targets': {}
        }
        
        if self.business_goals_path.exists():
            try:
                content = self.business_goals_path.read_text()
                
                # Simple parsing
                for line in content.split('\n'):
                    if 'Monthly goal:' in line:
                        try:
                            goals['revenue_target'] = line.split('$')[1].strip()
                        except:
                            pass
                    if 'Current MTD:' in line:
                        try:
                            goals['current_mtd'] = float(line.split('$')[1].strip())
                        except:
                            pass
            except Exception as e:
                logger.debug(f"Error reading business goals: {e}")
        
        return goals
    
    def generate_briefing(self) -> Path:
        """Generate the complete CEO briefing."""
        week_start, week_end = self.get_date_range()
        today = datetime.now()
        
        # Gather all data
        revenue = self.analyze_revenue()
        tasks = self.analyze_completed_tasks()
        bottlenecks = self.analyze_bottlenecks()
        subscriptions = self.audit_subscriptions()
        social = self.analyze_social_media()
        goals = self.get_business_goals()
        
        # Calculate progress
        try:
            target = float(goals['revenue_target'].replace(',', '').replace('$', ''))
            progress = (goals['current_mtd'] / target * 100) if target > 0 else 0
        except:
            progress = 0
        
        # Generate briefing content
        briefing_date = today.strftime('%Y-%m-%d')
        filename = f"{briefing_date}_Weekly_CEO_Briefing.md"
        
        content = f"""---
generated: {today.isoformat()}
period: {week_start.strftime('%Y-%m-%d')} to {week_end.strftime('%Y-%m-%d')}
type: weekly_briefing
---

# 📊 Weekly CEO Briefing

**Period:** {week_start.strftime('%B %d, %Y')} - {week_end.strftime('%B %d, %Y')}  
**Generated:** {today.strftime('%B %d, %Y at %I:%M %p')}

---

## 🎯 Executive Summary

| Metric | Value | Target | Status |
|--------|-------|--------|--------|
| Revenue MTD | ${goals['current_mtd']:,.2f} | ${goals['revenue_target']} | {'✅ On Track' if progress >= 50 else '⚠️ Behind'} |
| Progress | {progress:.1f}% | 100% | {'✅' if progress >= 50 else '⚠️'} |
| Tasks Completed | {tasks['total']} | - | ✅ |
| Bottlenecks | {len(bottlenecks['stuck_items'])} | 0 | {'⚠️' if bottlenecks['stuck_items'] else '✅'} |

---

## 💰 Revenue Analysis

### This Week
- **Total Revenue:** ${revenue['this_week']:,.2f}
- **Invoices Processed:** {revenue['invoice_count']}
- **Paid:** {revenue['paid_count']} | **Pending:** {revenue['pending_count']}

### Month-to-Date
- **Total MTD:** ${goals['current_mtd']:,.2f}
- **Monthly Target:** ${goals['revenue_target']}
- **Progress:** {progress:.1f}%

---

## ✅ Completed Tasks This Week

**Total:** {tasks['total']} tasks completed

### By Category
| Category | Count |
|----------|-------|
| Email Processing | {tasks['by_category'].get('email', 0)} |
| Social Media | {tasks['by_category'].get('social_media', 0)} |
| File Processing | {tasks['by_category'].get('file_processing', 0)} |
| Messaging | {tasks['by_category'].get('messaging', 0)} |
| Other | {tasks['by_category'].get('other', 0)} |

### By Source
| Source | Count |
|--------|-------|
| Gmail | {tasks['by_source'].get('gmail', 0)} |
| LinkedIn | {tasks['by_source'].get('linkedin', 0)} |
| Facebook | {tasks['by_source'].get('facebook', 0)} |
| Instagram | {tasks['by_source'].get('instagram', 0)} |
| WhatsApp | {tasks['by_source'].get('whatsapp', 0)} |
| File System | {tasks['by_source'].get('filesystem', 0)} |

---

## ⚠️ Bottlenecks & Issues

"""
        
        if bottlenecks['stuck_items']:
            content += "### Stuck Items (>48 hours in Needs_Action)\n\n"
            content += "| Item | Age (hours) | Severity |\n"
            content += "|------|-------------|----------|\n"
            for item in bottlenecks['stuck_items'][:10]:  # Top 10
                content += f"| {item['file']} | {item['age_hours']} | {item['severity']} |\n"
        else:
            content += "✅ **No bottlenecks identified** - All items processed within SLA.\n"
        
        content += f"""
---

## 📱 Social Media Performance

| Platform | Posts This Week | Status |
|----------|-----------------|--------|
| LinkedIn | {social['linkedin']['posts']} | {social['linkedin']['status']} |
| Facebook | {social['facebook']['posts']} | {social['facebook']['status']} |
| Instagram | {social['instagram']['posts']} | {social['instagram']['status']} |
| Twitter | {social['twitter']['posts']} | {social['twitter']['status']} |

---

## 💳 Subscription Audit

**Identified Subscriptions:** {', '.join(subscriptions['subscriptions_found']) if subscriptions['subscriptions_found'] else 'None detected'}

**Estimated Monthly Cost:** ${subscriptions['total_monthly_cost']:.2f}

"""
        
        if subscriptions['recommendations']:
            content += "### Recommendations\n"
            for rec in subscriptions['recommendations']:
                content += f"- {rec}\n"
        
        content += f"""
---

## 🎯 Proactive Suggestions

"""
        
        # Generate dynamic suggestions
        suggestions = []
        
        if progress < 30:
            suggestions.append("🔴 **Revenue Alert:** MTD progress is below 30%. Consider aggressive outreach.")
        
        if len(bottlenecks['stuck_items']) > 3:
            suggestions.append(f"🟡 **Bottleneck Alert:** {len(bottlenecks['stuck_items'])} items stuck. Review Needs_Action folder.")
        
        if subscriptions['total_monthly_cost'] > 100:
            suggestions.append(f"🟡 **Cost Alert:** Subscription costs (${subscriptions['total_monthly_cost']:.2f}/mo) are high. Review for unused services.")
        
        if tasks['total'] < 5:
            suggestions.append("🟢 **Opportunity:** Low task volume. Time for strategic initiatives.")
        
        if social['linkedin']['posts'] == 0:
            suggestions.append("🟢 **Social Media:** No LinkedIn posts this week. Schedule business updates.")
        
        if not suggestions:
            suggestions.append("✅ All systems operating normally. Continue current workflows.")
        
        for i, suggestion in enumerate(suggestions, 1):
            content += f"{i}. {suggestion}\n"
        
        content += f"""
---

## 📅 Upcoming Deadlines

*Review Business_Goals.md for active project deadlines.*

---

## 📈 Week-over-Week Comparison

| Metric | This Week | Last Week | Change |
|--------|-----------|-----------|--------|
| Revenue | ${revenue['this_week']:,.2f} | TBD | - |
| Tasks | {tasks['total']} | TBD | - |
| Social Posts | {sum(s['posts'] for s in social.values())} | TBD | - |

*Note: Historical comparison requires previous briefings.*

---

## 📝 Notes

- Review pending approvals in `/Pending_Approval`
- Check Odoo for detailed financial reports
- Respond to high-priority items in `Needs_Action`

---

*Briefing generated by AI Employee v1.0 (Gold Tier)*
"""
        
        # Write briefing
        filepath = self.briefings_path / filename
        filepath.write_text(content, encoding='utf-8')
        logger.info(f"Briefing generated: {filepath}")
        
        return filepath


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("Usage: python weekly_ceo_briefing.py <vault_path>")
        print("Example: python weekly_ceo_briefing.py AI_Employee_Vault")
        sys.exit(1)
    
    vault_path = sys.argv[1]
    
    generator = WeeklyBriefingGenerator(vault_path)
    
    logger.info(f"Generating Weekly CEO Briefing")
    logger.info(f"Vault: {vault_path}")
    
    try:
        filepath = generator.generate_briefing()
        print(f"\n✅ Briefing generated successfully!")
        print(f"📄 File: {filepath}")
    except Exception as e:
        logger.error(f"Failed to generate briefing: {e}")
        raise


if __name__ == '__main__':
    main()
