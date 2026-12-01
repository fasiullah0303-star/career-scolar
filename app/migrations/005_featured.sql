-- Lets the editor pick listings to show in "Featured scholarships" on the home page.
ALTER TABLE opportunities ADD COLUMN featured INTEGER NOT NULL DEFAULT 0;
