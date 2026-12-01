-- Run once in Supabase: SQL Editor -> New query -> paste -> Run.
-- supplier_cost is intentionally NOT stored anywhere.

create table if not exists uploads (
  upload_id        text primary key,
  source_filename  text not null,
  upload_date      date not null,
  uploaded_by      text not null,
  total_items      integer not null,
  flagged_items    integer not null,
  created_at       timestamptz default now()
);

create table if not exists recommendations (
  id                    text primary key,
  upload_id             text not null references uploads(upload_id),
  item_name             text not null,
  current_stock         integer not null,
  average_daily_sales   numeric,
  days_left             numeric,
  profit_margin         numeric,
  recommendation_type   text not null,
  original_quantity     integer,
  modified_quantity     integer,
  justification         text,
  justification_source  text,
  missing_fields        jsonb not null default '[]',
  status                text not null default 'pending review'
                        check (status in ('pending review','approved','rejected','modified')),
  review_reason         text,
  source_filename       text not null,
  source_row            integer not null,
  upload_date           date not null,
  created_at            timestamptz default now()
);

create table if not exists review_log (
  id                 bigint generated always as identity primary key,
  recommendation_id  text not null references recommendations(id),
  item_name          text not null,
  action             text not null check (action in ('approve','reject','modify')),
  old_status         text not null,
  new_status         text not null,
  original_quantity  integer,
  new_quantity       integer,
  reason             text,
  reviewer           text not null,
  "timestamp"        timestamptz not null
);

-- Row Level Security: ON for every table. The log can be added to but never changed or deleted.
alter table uploads         enable row level security;
alter table recommendations enable row level security;
alter table review_log      enable row level security;

-- PROTOTYPE policies: the app uses the anon key and the program's own demo login, so these
-- allow the anon role. Anyone holding the key can read/write, so keep the key private.
-- (A later step would use Supabase Auth and policies per role.)
create policy "anon read uploads"    on uploads         for select to anon using (true);
create policy "anon add uploads"     on uploads         for insert to anon with check (true);
create policy "anon read recs"       on recommendations for select to anon using (true);
create policy "anon add recs"        on recommendations for insert to anon with check (true);
create policy "anon update recs"     on recommendations for update to anon using (true) with check (true);
create policy "anon read log"        on review_log      for select to anon using (true);
create policy "anon add log"         on review_log      for insert to anon with check (true);