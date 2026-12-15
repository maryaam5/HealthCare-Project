### Database Backup and Sharing

The populated PostgreSQL data warehouse is shared as a PostgreSQL custom-format backup file named `healthcare_dwh.backup`.

**Creating the backup:**

```powershell
pg_dump -U postgres -h localhost -p 5432 -d healthcare_dwh -F c -f .\healthcare_dwh.backup
```

**Sharing the backup:**

Upload `healthcare_dwh.backup` as an asset in a GitHub Release so team members can download the populated database.

**Restoring the database on another computer:**

1. Install PostgreSQL and download `healthcare_dwh.backup`.
2. Create an empty database:

```powershell
createdb -U postgres -h localhost -p 5432 healthcare_dwh
```

3. Restore the backup:

```powershell
pg_restore -U postgres -h localhost -p 5432 -d healthcare_dwh .\healthcare_dwh.backup
```

After restoration, the team member can access the warehouse through pgAdmin or PostgreSQL using their local connection.

**Note:** Each restoration creates an independent local copy of the database. Changes made to one copy are not automatically synchronized with other team members' databases.