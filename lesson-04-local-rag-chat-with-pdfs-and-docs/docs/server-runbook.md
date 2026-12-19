# Emmanuel Corels Academy Server Runbook

## Nightly Backups
Nightly backups of the academy servers start at 2:00 AM and are stored on the backup drive /mnt/backup. Backups are kept for 30 days.

## Restarting the Web Server
To restart the academy web server, run: sudo systemctl restart nginx
After the restart, check its status with: systemctl status nginx

## Disk Space Alerts
If disk usage on any server goes above 85 percent, the monitoring system sends an alert to the on-call engineer.

## Maintenance Window
The weekly maintenance window is every Sunday from 1:00 AM to 3:00 AM.
