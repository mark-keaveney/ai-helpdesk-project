CREATE TABLE IF NOT EXISTS Issue (
  IssueId        INTEGER PRIMARY KEY,
  Description    TEXT NOT NULL,
  CurrentStatus  TEXT NOT NULL,
  CreatedAt      TEXT NOT NULL,
  ClosedAt       TEXT
);

CREATE TABLE IF NOT EXISTS Analyst (
  AnalystId   INTEGER PRIMARY KEY,
  Name        TEXT NOT NULL,
  Email       TEXT NOT NULL,
  IsActive    INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS AiDecisionLog (
  DecisionId        INTEGER PRIMARY KEY,
  IssueId           INTEGER NOT NULL,
  DecisionType      TEXT NOT NULL,
  SuggestedValue    TEXT NOT NULL,
  ConfidenceScore   REAL NOT NULL,
  ModelVersion      TEXT NOT NULL,
  IsAccepted        INTEGER NOT NULL,
  CreatedAt         TEXT NOT NULL,
  FOREIGN KEY (IssueId) REFERENCES Issue(IssueId)
);

CREATE TABLE IF NOT EXISTS IssueAssignment (
  AssignmentId      INTEGER PRIMARY KEY,
  IssueId           INTEGER NOT NULL,
  AnalystId         INTEGER NOT NULL,
  AssignedByAi      INTEGER NOT NULL,
  AssignmentReason  TEXT,
  Status            TEXT NOT NULL,
  AssignedAt        TEXT NOT NULL,
  FOREIGN KEY (IssueId) REFERENCES Issue(IssueId),
  FOREIGN KEY (AnalystId) REFERENCES Analyst(AnalystId)
);

CREATE TABLE IF NOT EXISTS GamificationLedger (
  TransactionId    INTEGER PRIMARY KEY,
  AnalystId        INTEGER NOT NULL,
  EventType        TEXT NOT NULL,
  PointsAwarded    INTEGER NOT NULL,
  RelatedEntityId  INTEGER,
  Timestamp        TEXT NOT NULL,
  FOREIGN KEY (AnalystId) REFERENCES Analyst(AnalystId)
);

CREATE TABLE IF NOT EXISTS AnalystProfile (
  ProfileId      INTEGER PRIMARY KEY,
  AnalystId      INTEGER NOT NULL UNIQUE,
  TotalXpScore   INTEGER NOT NULL,
  CurrentLevel   TEXT NOT NULL,
  BadgesEarned   TEXT,
  FOREIGN KEY (AnalystId) REFERENCES Analyst(AnalystId)
);

CREATE TABLE IF NOT EXISTS Expertise (
  SkillId     INTEGER PRIMARY KEY,
  SkillName   TEXT NOT NULL,
  Domain      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS AnalystExpertise (
  AnalystId          INTEGER NOT NULL,
  SkillId            INTEGER NOT NULL,
  ProficiencyLevel   INTEGER NOT NULL,
  PRIMARY KEY (AnalystId, SkillId),
  FOREIGN KEY (AnalystId) REFERENCES Analyst(AnalystId),
  FOREIGN KEY (SkillId) REFERENCES Expertise(SkillId)
);

CREATE TABLE IF NOT EXISTS KnowledgeArticle (
  ArticleId          INTEGER PRIMARY KEY,
  SourceIssueId      INTEGER NOT NULL,
  AuthorAnalystId    INTEGER NOT NULL,
  Content            TEXT NOT NULL,
  AiRelevanceScore   REAL NOT NULL,
  FOREIGN KEY (SourceIssueId) REFERENCES Issue(IssueId),
  FOREIGN KEY (AuthorAnalystId) REFERENCES Analyst(AnalystId)
);
