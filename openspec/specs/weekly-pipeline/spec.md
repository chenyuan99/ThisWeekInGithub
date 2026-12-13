# Weekly pipeline

## Purpose

Build a reviewable discovery catalog without treating reposts as independent recommendations.

## Requirements

### Requirement: Identity

The pipeline MUST identify each edition by creator and issue and normalize repository paths case-insensitively.

#### Scenario: Two editions with the same number
- **WHEN** different creators publish issue 120
- **THEN** their citations remain separate

### Requirement: History

The collector MUST preserve an existing dated snapshot and reject incomplete runs during outages.

#### Scenario: Weekly retry
- **WHEN** the same day is collected twice
- **THEN** the first successful snapshot is retained

### Requirement: Video

Discovery MUST preserve curated identifiers and reject conflicting episode matches.

#### Scenario: Repost
- **WHEN** a second video URL conflicts with the saved mapping
- **THEN** the saved mapping survives and a conflict is reported

### Requirement: Attribution

The index MUST count a creator once per repository across issues and platforms.

#### Scenario: Multiple mentions
- **WHEN** a project recurs in two issues from one creator
- **THEN** both citations remain but only one endorsement is counted

### Requirement: Review

The publisher MUST reject elevated editorial claims without evidence.

#### Scenario: Unreviewed discovery
- **WHEN** a project is marked tested without a test record
- **THEN** validation fails before publication
