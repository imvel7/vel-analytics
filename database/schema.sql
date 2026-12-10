create table if not exists predictions (
  id bigint generated always as identity primary key,
  created_at timestamptz not null default now(),
  match_name text not null,
  match_time timestamptz not null,
  market text not null,
  selection text not null,
  probability numeric check (probability between 0 and 100),
  actual_result text,
  status text not null default 'pending' check (status in ('pending','won','lost'))
);
create table if not exists coupons (
  id bigint generated always as identity primary key,
  created_at timestamptz not null default now(),
  selections jsonb not null,
  total_odds numeric not null check (total_odds >= 1)
);
create table if not exists odds (
  id bigint generated always as identity primary key,
  updated_at timestamptz not null default now(),
  match_name text not null,
  market text not null,
  selection text not null,
  odd numeric not null check (odd > 1),
  source text not null
);
-- RLS açık, politika yok: yalnızca sunucudaki gizli anahtar erişebilir.
alter table predictions enable row level security;
alter table coupons enable row level security;
alter table odds enable row level security;
grant usage on schema public to service_role;
grant all on predictions, coupons, odds to service_role;
