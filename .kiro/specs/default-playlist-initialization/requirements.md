# Requirements Document

## Introduction

The Songlen application needs proper default playlist initialization to ensure users see content when first opening the application, rather than a blank page.

## Glossary

- **Default_Playlist**: A playlist marked with `is_default=True` that serves as the initial landing page
- **Database_Initializer**: The script responsible for setting up initial database state
- **Router**: The frontend routing system that determines which page to display
- **Playlist_Store**: The frontend state management for playlist data

## Requirements

### Requirement 1: Ensure Default Playlist Exists

**User Story:** As a new user opening the application for the first time, I want to see a default playlist, so that I have a starting point to add my first scores.

#### Acceptance Criteria

1. WHEN the database is initialized, THE Database_Initializer SHALL create a default playlist if none exists
2. WHEN multiple playlists exist, THE System SHALL identify the playlist with `is_default=True` and highest ID as the default
3. WHEN no default playlist exists, THE Database_Initializer SHALL create one named "默认歌单"
4. THE Default_Playlist SHALL have `is_default=True` flag set

### Requirement 2: Fix Default Route Handling

**User Story:** As a user accessing the application root URL, I want to be automatically redirected to the default playlist, so that I see content immediately.

#### Acceptance Criteria

1. WHEN a user visits the root URL "/", THE Router SHALL redirect to the actual default playlist ID
2. WHEN the default playlist is determined, THE Router SHALL use the numeric ID instead of the string "default"
3. WHEN no playlists exist, THE System SHALL create a default playlist and redirect to it
4. THE Router SHALL handle the case where playlists are still loading

### Requirement 3: Improve Application Startup Flow

**User Story:** As a user, I want the application to load smoothly with proper default content, so that I have a good first impression and clear next steps.

#### Acceptance Criteria

1. WHEN the application starts, THE Playlist_Store SHALL fetch all playlists before routing
2. WHEN playlists are loaded, THE System SHALL determine the correct default playlist
3. WHEN the default playlist is empty, THE System SHALL show appropriate empty state with clear call-to-action
4. THE System SHALL handle loading states gracefully during initialization

### Requirement 4: Database Migration for Existing Users

**User Story:** As an existing user with data but no default playlist, I want the system to automatically designate one of my playlists as default, so that my existing workflow is not disrupted.

#### Acceptance Criteria

1. WHEN existing playlists have no default flag, THE Database_Initializer SHALL mark the first playlist as default
2. WHEN migrating existing data, THE System SHALL preserve all existing playlist and score data
3. WHEN multiple playlists exist without default flags, THE System SHALL choose the one with the lowest ID as default
4. THE Migration SHALL be idempotent and safe to run multiple times
