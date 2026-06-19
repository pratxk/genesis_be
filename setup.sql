-- ============================================================================
-- Genesis — one-time database setup.
-- Paste this into the Supabase SQL editor (Dashboard -> SQL Editor -> New query).
-- ============================================================================

create table if not exists worlds (
  id uuid primary key default gen_random_uuid(),
  theme text not null,
  seed bigint not null,
  spec_jsonb jsonb,
  status text default 'generating',
  asset_manifest_jsonb jsonb,
  created_at timestamptz default now()
);

create table if not exists sessions (
  id uuid primary key default gen_random_uuid(),
  world_id uuid references worlds(id),
  started_at timestamptz default now(),
  player_state_jsonb jsonb
);

create table if not exists npcs (
  id uuid primary key default gen_random_uuid(),
  world_id uuid references worlds(id),
  name text not null,
  persona_jsonb jsonb,
  goals_jsonb jsonb,
  pos jsonb
);

create table if not exists events (
  id uuid primary key default gen_random_uuid(),
  world_id uuid references worlds(id),
  t timestamptz default now(),
  type text,
  payload_jsonb jsonb
);

create index if not exists worlds_theme_idx on worlds (theme);
create index if not exists npcs_world_idx on npcs (world_id);
create index if not exists events_world_idx on events (world_id);
