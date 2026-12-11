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

-- 2. aşama
create table if not exists fixtures (
  id bigint primary key, source text not null, league text not null,
  utc_date timestamptz not null, status text not null, home text not null, away text not null,
  ht_home int, ht_away int, ft_home int, ft_away int, fetched_at timestamptz not null default now()
);
create index if not exists fixtures_date_idx on fixtures (utc_date);
create index if not exists fixtures_home_idx on fixtures (home, utc_date);
create index if not exists fixtures_away_idx on fixtures (away, utc_date);
create table if not exists api_usage (
  id bigint generated always as identity primary key, called_at timestamptz not null default now(),
  source text not null, endpoint text not null, status_code int not null
);
create index if not exists api_usage_time_idx on api_usage (called_at);
alter table fixtures enable row level security;
alter table api_usage enable row level security;
grant all on fixtures, api_usage to service_role;

-- 3. aşama
alter table predictions add column if not exists fixture_id bigint, add column if not exists league text, add column if not exists model text;
create unique index if not exists predictions_model_idx on predictions (fixture_id, market, model);

-- 4. aşama
alter table odds add column if not exists fixture_id bigint, add column if not exists league text, add column if not exists kickoff timestamptz, add column if not exists origin text not null default 'manual';
create index if not exists odds_match_idx on odds (league, kickoff, match_name);

-- 5. aşama
create table if not exists telegram_users (chat_id bigint primary key, program boolean not null default true, sonuc boolean not null default true, analiz boolean not null default true);
create table if not exists telegram_sent (key text primary key, sent_at timestamptz not null default now());
alter table telegram_users enable row level security;
alter table telegram_sent enable row level security;
grant all on telegram_users, telegram_sent to service_role;

-- 5. aşama
create table if not exists telegram_users (chat_id bigint primary key, gunluk boolean not null default true, canli boolean not null default false, rapor boolean not null default true);
create table if not exists telegram_sent (key text primary key, created_at timestamptz not null default now());
alter table telegram_users enable row level security;
alter table telegram_sent enable row level security;
grant all on telegram_users, telegram_sent to service_role;
