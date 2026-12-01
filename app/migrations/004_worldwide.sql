-- The site is now for students everywhere and written only in English.
-- Urdu guides are taken off the site (kept as drafts, so nothing is lost).
UPDATE guides SET status = 'draft' WHERE lang = 'ur' AND status = 'published';
