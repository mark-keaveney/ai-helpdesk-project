CREATE TABLE IF NOT EXISTS Ticket (
  TicketId            TEXT PRIMARY KEY,
  DataWindowDate      TEXT,
  SourceChannel       TEXT,
  CreatedAt           TEXT,
  Category            TEXT,
  Priority            TEXT,
  ResolverGroupId     TEXT,
  AssignedAnalystId   TEXT,
  SlaTargetMinutes    INTEGER,
  SlaBreached         INTEGER,
  IsAnonymised        INTEGER
);

CREATE TABLE IF NOT EXISTS BaselineMetrics (
  TicketId              TEXT PRIMARY KEY,
  FirstResponseAt        TEXT,
  AssignedAt             TEXT,
  WorkStartedAt          TEXT,
  ResolvedAt             TEXT,
  TtfrSeconds            INTEGER,
  TtrSeconds             INTEGER,
  QueueWaitSeconds       INTEGER,
  ReassignmentCount      INTEGER,
  ReopenCount            INTEGER,
  FOREIGN KEY (TicketId) REFERENCES Ticket(TicketId)
);

CREATE TABLE IF NOT EXISTS ExperimentRun (
  RunId         TEXT PRIMARY KEY,
  RunName       TEXT,
  RunAt         TEXT,
  ModelVersion  TEXT,
  PolicyVersion TEXT,
  Notes         TEXT
);

CREATE TABLE IF NOT EXISTS ProposedOutcome (
  RunId                    TEXT NOT NULL,
  TicketId                 TEXT NOT NULL,
  PredictedCategory        TEXT,
  PredictedPriority        TEXT,
  PredictedResolverGroupId TEXT,
  PredictedAssigneeId      TEXT,
  ConfidenceScore          REAL,
  RecommendedActionsJson   TEXT,
  ExplanationTraceJson     TEXT,
  PRIMARY KEY (RunId, TicketId),
  FOREIGN KEY (RunId) REFERENCES ExperimentRun(RunId),
  FOREIGN KEY (TicketId) REFERENCES Ticket(TicketId)
);

CREATE TABLE IF NOT EXISTS ProposedMetrics (
  RunId                     TEXT NOT NULL,
  TicketId                  TEXT NOT NULL,
  TriageCompletedAt         TEXT,
  ExpectedTtfrSeconds       INTEGER,
  ExpectedTtrSeconds        INTEGER,
  ExpectedQueueWaitSeconds  INTEGER,
  ExpectedReassignmentCount INTEGER,
  SlaRiskScore              REAL,
  ProfileId                 TEXT,
  PRIMARY KEY (RunId, TicketId),
  FOREIGN KEY (RunId) REFERENCES ExperimentRun(RunId),
  FOREIGN KEY (TicketId) REFERENCES Ticket(TicketId)
);

CREATE TABLE IF NOT EXISTS HandlingTimeProfile (
  ProfileId       TEXT PRIMARY KEY,
  ResolverGroupId  TEXT,
  Category         TEXT,
  Priority         TEXT,
  Metric           TEXT,
  P50Seconds       INTEGER,
  P90Seconds       INTEGER,
  NSamples         INTEGER,
  WindowStart      TEXT,
  WindowEnd        TEXT
);

CREATE TABLE IF NOT EXISTS RunEvalSummary (
  RunId                  TEXT PRIMARY KEY,
  BaselineMeanTtfr       REAL,
  ProposedMeanTtfr       REAL,
  BaselineMeanTtr        REAL,
  ProposedMeanTtr        REAL,
  SlaBreachRateBaseline  REAL,
  SlaBreachRateProposed  REAL,
  RoutingAccuracy        REAL,
  PriorityAccuracy       REAL,
  Notes                  TEXT,
  FOREIGN KEY (RunId) REFERENCES ExperimentRun(RunId)
);
