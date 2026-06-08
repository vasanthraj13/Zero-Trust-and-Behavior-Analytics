-- Seed data
INSERT INTO users (username, full_name, role) VALUES
('ajay', 'Ajay kumar', 'user') ON CONFLICT DO NOTHING;
INSERT INTO users (username, full_name, role) VALUES
('admin', 'Administrator', 'admin') ON CONFLICT DO NOTHING;
