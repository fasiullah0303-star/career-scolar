-- Expired listings should not stay on the site. By default every listing is now deleted once its deadline has
-- passed (not only imported ones), and straight away instead of three days later. Both can be changed in
-- Admin > Automatic import.
UPDATE settings SET value = 'all' WHERE key = 'expire_scope' AND value = 'imported';
UPDATE settings SET value = '0' WHERE key = 'expire_delete_days' AND value = '3';
