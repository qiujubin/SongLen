# Requirements Document

## Introduction

The audio synchronization binding mode needs to be improved to support a more intuitive workflow where users can continuously click "终" (end) buttons without manually setting "始" (start) times for each line, by automatically using the previous line's end time as the current line's start time.

## Glossary

- **Binding_Mode**: The audio synchronization mode where users bind audio timestamps to sheet music lines
- **Start_Time**: The beginning timestamp of a music line (始)
- **End_Time**: The ending timestamp of a music line (终)
- **Line_Sequence**: The ordered sequence of sheet music lines
- **Auto_Continuation**: Automatic setting of start time based on previous line's end time

## Requirements

### Requirement 1: Smart Start Time Auto-Assignment

**User Story:** As a user binding audio to sheet music, I want the system to automatically set the start time of the current line to the previous line's end time when I haven't manually set a start time, so that I can work more efficiently by only clicking "终" buttons.

#### Acceptance Criteria

1. WHEN I click "终" on a line without having clicked "始", THE System SHALL automatically set the current line's start time to the previous line's end time
2. WHEN the previous line has no end time set, THE System SHALL not auto-assign a start time
3. WHEN I manually click "始" for a line, THE System SHALL use that manually set time instead of auto-assignment
4. WHEN processing the first line, THE System SHALL not perform auto-assignment since there is no previous line

### Requirement 2: Seamless Workflow Support

**User Story:** As a user, I want to be able to work through the entire sheet music by only clicking "终" buttons in sequence, so that I can maintain focus on the audio timing without interruption.

#### Acceptance Criteria

1. WHEN I click "终" and move to the next line, THE System SHALL check if the next line needs auto-assignment
2. WHEN auto-assignment occurs, THE System SHALL provide visual feedback indicating the start time was automatically set
3. WHEN I want to override an auto-assigned start time, THE System SHALL allow me to manually click "始" to set a new time
4. THE System SHALL maintain the existing manual workflow for users who prefer to set both start and end times explicitly

### Requirement 3: Visual Feedback and Clarity

**User Story:** As a user, I want to clearly see which start times were auto-assigned versus manually set, so that I can review and adjust the synchronization as needed.

#### Acceptance Criteria

1. WHEN a start time is auto-assigned, THE System SHALL display a visual indicator (such as different color or icon)
2. WHEN displaying time values, THE System SHALL differentiate between manual and auto-assigned times
3. WHEN hovering over an auto-assigned time, THE System SHALL show a tooltip explaining it was automatically set
4. THE System SHALL allow easy conversion from auto-assigned to manual by clicking the "始" button

### Requirement 4: Backward Compatibility

**User Story:** As an existing user with established workflows, I want the new auto-assignment feature to not interfere with my current binding methods, so that I can choose when to use the new feature.

#### Acceptance Criteria

1. WHEN I use the traditional workflow (clicking both "始" and "终"), THE System SHALL work exactly as before
2. WHEN I have existing sync data, THE System SHALL not modify previously set times
3. WHEN I disable auto-assignment, THE System SHALL revert to the original behavior
4. THE System SHALL provide a toggle option to enable/disable auto-assignment feature

### Requirement 5: Edge Case Handling

**User Story:** As a user, I want the system to handle edge cases gracefully when using auto-assignment, so that I don't encounter unexpected behavior.

#### Acceptance Criteria

1. WHEN the previous line's end time is greater than the audio duration, THE System SHALL not auto-assign
2. WHEN there are gaps in the line sequence (skipped lines), THE System SHALL handle auto-assignment appropriately
3. WHEN I delete or modify a previous line's end time, THE System SHALL update dependent auto-assigned start times
4. WHEN importing sync data from another track, THE System SHALL preserve the auto-assignment relationships where possible
