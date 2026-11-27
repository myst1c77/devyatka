CREATE TABLE player (
  id text PRIMARY KEY,
  name text NOT NULL,
  scoring jsonb NOT NULL,
  career jsonb NOT NULL,
  club_goals integer NOT NULL CHECK (club_goals >= 0),
  country_goals integer NOT NULL CHECK (country_goals >= 0),
  CHECK ((scoring->>'goals')::integer = club_goals + country_goals)
);
CREATE TABLE club_period (
  player_id text NOT NULL REFERENCES player(id) ON DELETE CASCADE,
  period_index integer NOT NULL,
  details jsonb NOT NULL CHECK (length(details->>'name') > 0),
  PRIMARY KEY (player_id, period_index)
);
CREATE VIEW leaderboard AS
SELECT id, name, club_goals + country_goals AS goals,
  rank() OVER (ORDER BY club_goals + country_goals DESC)::integer AS rank
FROM player;
