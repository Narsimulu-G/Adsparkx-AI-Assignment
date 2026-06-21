# Database Backup and Restore Guide

This guide explains how to configure automated backups, create manual snapshots, and restore databases on the CloudScale Database service.

1. **Automated Backups**
   CloudScale automatically takes full backups of all databases once every 24 hours during your configured maintenance window. These backups are retained for:
   - Hobby Tier: 7 days
   - Professional Tier: 30 days
   - Enterprise Tier: 90 days
   All backups are encrypted at rest using AES-256 and stored across multiple geographic regions for high availability.

2. **Creating a Manual Snapshot**
   You can capture a manual backup (snapshot) at any time:
   - Go to **Databases** in the CloudScale Console.
   - Select your database cluster.
   - Click on the **Backups** tab.
   - Click **Create Snapshot**, enter a description, and confirm.
   *Note: Manual snapshots do not expire and count towards your storage allocation limits.*

3. **Restoring a Database**
   To restore a database to a previous state:
   - In the **Backups** tab, find the automated backup or manual snapshot you want to restore.
   - Click the **Restore** button.
   - Choose whether to restore to a **New Database Cluster** (recommended, to prevent overwriting live data) or to overwrite the **Existing Cluster** (dangerous, requires MFA verification).
   - Click **Start Restore**. Restoring can take from 5 minutes to several hours depending on database size.
