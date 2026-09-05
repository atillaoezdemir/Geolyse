-- Run this once against the provisioned PostgreSQL instance as an admin user.
-- Keep the GEOlyse application database and Prefect database logically separate.

CREATE DATABASE prefect OWNER geolyse_admin;
