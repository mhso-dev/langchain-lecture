-- lab.py verifies the dedicated container before executing this file.
DROP SCHEMA IF EXISTS workshop CASCADE;
CREATE SCHEMA workshop;
SET search_path TO workshop;
CREATE TABLE studios (
 studio_id integer PRIMARY KEY, name text NOT NULL UNIQUE, district text NOT NULL
);
CREATE TABLE members (
 member_id integer PRIMARY KEY, display_name text NOT NULL,
 email text NOT NULL UNIQUE, joined_on date NOT NULL, tier text NOT NULL CHECK(tier IN ('basic','plus'))
);
CREATE TABLE classes (
 class_id integer PRIMARY KEY, studio_id integer NOT NULL REFERENCES studios,
 title text NOT NULL, category text NOT NULL, price_won integer NOT NULL CHECK(price_won>0)
);
CREATE TABLE sessions (
 session_id integer PRIMARY KEY, class_id integer NOT NULL REFERENCES classes,
 starts_at timestamptz NOT NULL, capacity integer NOT NULL CHECK(capacity>0),
 seats_left integer NOT NULL CHECK(seats_left>=0 AND seats_left<=capacity),
 UNIQUE(class_id, starts_at)
);
CREATE TABLE reservations (
 reservation_id integer PRIMARY KEY, session_id integer NOT NULL REFERENCES sessions,
 member_id integer NOT NULL REFERENCES members, request_key text NOT NULL UNIQUE,
 status text NOT NULL CHECK(status IN ('confirmed','completed','no_show','cancelled','waitlisted')),
 booked_at timestamptz NOT NULL, quoted_won integer NOT NULL CHECK(quoted_won>0),
 UNIQUE(session_id, member_id)
);
CREATE TABLE reservation_events (
 event_id integer PRIMARY KEY, reservation_id integer NOT NULL REFERENCES reservations,
 occurred_at timestamptz NOT NULL, from_status text,
 to_status text NOT NULL CHECK(to_status IN ('confirmed','completed','no_show','cancelled','waitlisted')),
 reason text NOT NULL,
 CHECK(from_status IS NULL OR from_status IN ('confirmed','completed','no_show','cancelled','waitlisted'))
);
CREATE TABLE payments (
 payment_id integer PRIMARY KEY, reservation_id integer NOT NULL REFERENCES reservations,
 occurred_at timestamptz NOT NULL, kind text NOT NULL CHECK(kind IN ('charge','refund')),
 amount_won integer NOT NULL CHECK(amount_won>0), provider_ref text NOT NULL UNIQUE
);
CREATE TABLE attendance (
 reservation_id integer PRIMARY KEY REFERENCES reservations,
 checked_at timestamptz, outcome text NOT NULL CHECK(outcome IN ('attended','absent')),
 CHECK((outcome='attended' AND checked_at IS NOT NULL) OR (outcome='absent' AND checked_at IS NULL))
);
CREATE INDEX reservation_session_idx ON reservations(session_id);
CREATE INDEX reservation_member_idx ON reservations(member_id);
CREATE INDEX event_reservation_idx ON reservation_events(reservation_id, occurred_at);
CREATE INDEX payment_reservation_idx ON payments(reservation_id);
-- Cross-table rules (refund limits, capacity consistency and event transitions)
-- are checked by audit queries and must be maintained by the write transaction protocol.
