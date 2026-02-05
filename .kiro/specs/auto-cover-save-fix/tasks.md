# Implementation Plan: Auto Cover Save Fix

## Overview

This implementation plan fixes the auto-cover save functionality by addressing frontend state management issues and ensuring proper data flow between the frontend form and backend API. The tasks are organized to fix the core issue first, then add comprehensive testing and error handling.

## Tasks

- [x] 1. Fix frontend cover state management
  - Modify the `selectCover` function in Edit.vue to properly update form state
  - Ensure `currentFiles.cover_path` is updated when auto-cover is selected
  - Clear `files.cover_file` when auto-cover is selected to avoid conflicts
  - _Requirements: 1.1, 1.3, 6.2_

- [x] 1.1 Write property test for form state management
  - **Property 1: Form State Management for Auto-Cover Selection**
  - **Validates: Requirements 1.1, 1.3, 6.2**

- [x] 2. Fix form data transmission
  - Modify the `submit` function in Edit.vue to include cover_path in FormData
  - Ensure cover_path is only included when no uploaded file is present
  - Handle both create and update scenarios consistently
  - _Requirements: 2.1, 6.3_

- [x] 2.1 Write property test for form data transmission
  - **Property 2: Form Data Transmission Completeness**
  - **Validates: Requirements 2.1, 6.3**

- [x] 3. Verify backend API cover path handling
  - Review and test the existing cover_path parameter handling in update_score endpoint
  - Ensure proper prioritization of uploaded files over paths
  - Verify path validation and normalization
  - _Requirements: 2.2, 2.4, 3.1, 2.3_

- [x] 3.1 Write property test for API cover path processing
  - **Property 3: API Cover Path Processing**
  - **Validates: Requirements 2.2, 2.4, 3.1**

- [x] 3.2 Write property test for file priority handling
  - **Property 4: File Priority Handling**
  - **Validates: Requirements 2.3**

- [x] 4. Implement cover path validation and formatting
  - Add path validation in the backend to ensure files exist
  - Implement consistent path format normalization (relative paths)
  - Add error handling for invalid or missing files
  - _Requirements: 5.1, 5.3_

- [x] 4.1 Write property test for cover path validation
  - **Property 5: Cover Path Validation and Format**
  - **Validates: Requirements 5.1, 5.3**

- [x] 5. Fix form initialization with existing covers
  - Ensure Edit.vue correctly loads existing cover paths when editing scores
  - Display "已存在" status for existing covers
  - Properly populate currentFiles state on form load
  - _Requirements: 6.1, 3.3_

- [x] 5.1 Write property test for form initialization
  - **Property 6: Form Initialization with Existing Covers**
  - **Validates: Requirements 6.1, 3.3**

- [x] 6. Checkpoint - Core functionality verification
  - Ensure all tests pass, ask the user if questions arise.

- [x] 7. Implement comprehensive error handling
  - Add frontend error handling for cover download failures
  - Add backend error handling for missing or invalid cover files
  - Implement graceful degradation when covers cannot be saved
  - Add user-friendly error messages in Chinese
  - _Requirements: 4.1, 4.2, 4.3, 4.4_

- [x] 7.1 Write unit tests for error handling scenarios
  - Test network failures during cover download
  - Test invalid cover paths
  - Test missing cover files
  - _Requirements: 4.1, 4.2_

- [x] 8. Add file preservation and accessibility features
  - Ensure old cover files are preserved during updates
  - Verify cover images are accessible via static file endpoint
  - Test file system permissions and access
  - _Requirements: 5.2, 3.4_

- [x] 8.1 Write property test for file preservation
  - **Property 7: File Preservation During Updates**
  - **Validates: Requirements 5.2**

- [x] 8.2 Write property test for static file accessibility
  - **Property 8: Static File Accessibility**
  - **Validates: Requirements 3.4**

- [x] 9. Ensure create/update consistency
  - Verify cover handling works consistently for both new score creation and existing score updates
  - Test both POST /scores and PUT /scores/{id} endpoints
  - Ensure identical behavior for cover processing
  - _Requirements: 5.4_

- [x] 9.1 Write property test for create/update consistency
  - **Property 9: Create and Update Consistency**
  - **Validates: Requirements 5.4**

- [x] 10. Add integration tests
  - [x] 10.1 Test complete user workflow: search → select → save → verify
    - Test the full flow from cover search to successful save
    - _Requirements: 3.2_

- [x] 10.2 Write integration tests for navigation scenarios
  - Test cover display after navigation to score list
  - Test cover display in detail view
  - _Requirements: 3.2_

- [x] 11. Final checkpoint and validation
  - Ensure all tests pass, ask the user if questions arise.
  - Verify the original issue is resolved
  - Test with real cover URLs and file uploads
  - Confirm UI displays covers correctly after save

## Notes

- Each task references specific requirements for traceability
- Property tests validate universal correctness properties
- Unit tests validate specific examples and edge cases
- Integration tests verify end-to-end user workflows
- The core fix is in tasks 1-3, with comprehensive testing and error handling in later tasks
