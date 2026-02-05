# Design Document: Auto Cover Save Fix

## Overview

This design addresses the issue where users can successfully search and select covers through the auto-cover feature, but the selected cover is not saved when the form is submitted. The problem occurs due to improper state management and data flow between the frontend form and backend API.

The solution involves fixing the frontend state management to properly track auto-downloaded covers, ensuring correct form data transmission, and improving backend handling of cover path parameters.

## Architecture

The auto-cover save functionality involves three main components:

1. **Frontend Cover Selection State**: Manages the selected cover state in the Edit.vue component
2. **Form Data Transmission**: Ensures proper multipart form data includes cover path information
3. **Backend Cover Processing**: Handles both uploaded files and downloaded cover paths

```mermaid
sequenceDiagram
    participant User
    participant EditForm as Edit Form
    participant CoverAPI as Cover Download API
    participant ScoreAPI as Score Update API
    participant Database
    participant FileSystem

    User->>EditForm: Click "自动获取封面"
    EditForm->>CoverAPI: Search covers by song name
    CoverAPI-->>EditForm: Return search results
    User->>EditForm: Select a cover
    EditForm->>CoverAPI: Download selected cover
    CoverAPI->>FileSystem: Save cover image
    CoverAPI-->>EditForm: Return cover_path
    EditForm->>EditForm: Update currentFiles.cover_path
    User->>EditForm: Click "保存"
    EditForm->>ScoreAPI: Submit form with cover_path
    ScoreAPI->>Database: Update score with cover_path
    ScoreAPI-->>EditForm: Return updated score
    EditForm->>User: Show success message
</mermaid>

## Components and Interfaces

### Frontend Components

#### Edit Form State Management
The Edit.vue component needs to properly manage cover state:

```typescript
// Current state structure (needs fixing)
const currentFiles = ref({
    cover_path: '',  // This should be updated when auto-cover is selected
    // ... other file paths
})

const files = ref({
    cover_file: null,  // This should be cleared when auto-cover is selected
    // ... other files
})
```

#### Cover Selection Handler
The `selectCover` function needs to properly update form state:

```typescript
const selectCover = async (coverUrl: string) => {
    // Download cover and get path
    const response = await api.post('/download-cover', { cover_url: coverUrl })

    if (response.data.success) {
        // Update current files state
        currentFiles.value.cover_path = response.data.cover_path

        // Clear any uploaded file to avoid conflicts
        files.value.cover_file = null

        // Update UI to show selection
        showCoverSearchDialog.value = false
    }
}
```

#### Form Submission Handler
The `submit` function needs to include cover_path in form data:

```typescript
const submit = async () => {
    const formData = new FormData()

    // Add form fields
    Object.keys(form.value).forEach(key => {
        if (form.value[key] !== null && form.value[key] !== undefined) {
            formData.append(key, form.value[key])
        }
    })

    // Add files
    Object.keys(files.value).forEach(key => {
        if (files.value[key]) {
            formData.append(key, files.value[key])
        }
    })

    // Add cover path if no file uploaded but path exists
    if (!files.value.cover_file && currentFiles.value.cover_path) {
        formData.append('cover_path', currentFiles.value.cover_path)
    }

    // Submit form...
}
```

### Backend API Interfaces

#### Score Update Endpoint
The PUT `/scores/{id}` endpoint already supports `cover_path` parameter but needs verification:

```python
@app.put("/scores/{id}", response_model=schemas.Score)
def update_score(
    id: int,
    # ... other parameters
    cover_file: Optional[UploadFile] = File(None),
    cover_path: Optional[str] = Form(None),  # This parameter exists
    # ... other parameters
    db: Session = Depends(database.get_db)
):
    score = db.query(models.Score).filter(models.Score.id == id).first()
    if not score:
        raise HTTPException(status_code=404, detail="Score not found")

    # Handle cover: prioritize uploaded file, then use provided path
    if cover_file:
        score.cover_path = save_upload_file(cover_file, "covers")
    elif cover_path is not None:
        score.cover_path = cover_path  # Use provided path

    db.commit()
    db.refresh(score)
    return score
```

#### Cover Download Endpoint
The POST `/download-cover` endpoint is working correctly and returns the proper format:

```python
@app.post("/download-cover")
def download_cover(request: dict):
    # ... download logic
    return {"success": True, "cover_path": f"covers/{filename}"}
```

## Data Models

### Frontend Data Models

#### Form State Interface
```typescript
interface FormState {
    title: string
    playlist_id: number | null
    // ... other form fields
}

interface FileState {
    cover_file: File | null
    sheet_file: File | null
    // ... other files
}

interface CurrentFileState {
    cover_path: string
    sheet_path: string
    // ... other paths
}
```

#### Cover Search Result Interface
```typescript
interface CoverSearchResult {
    song_name: string
    artist: string
    album: string
    cover_url: string
    song_id: string
    album_id: string
    netease_url: string
}
```

### Backend Data Models

The existing SQLAlchemy models are sufficient:

```python
class Score(Base):
    __tablename__ = "scores"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    cover_path = Column(String, nullable=True)  # Stores relative path
    # ... other fields
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system-essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

Based on the prework analysis, the following properties have been identified to validate the auto-cover save functionality:

### Property 1: Form State Management for Auto-Cover Selection
*For any* auto-cover selection operation, when a user selects a cover through the search dialog, the form state should be updated with the new cover path and any conflicting uploaded file should be cleared
**Validates: Requirements 1.1, 1.3, 6.2**

### Property 2: Form Data Transmission Completeness
*For any* form submission with an auto-downloaded cover, the form data should include the cover_path parameter when no uploaded file is present
**Validates: Requirements 2.1, 6.3**

### Property 3: API Cover Path Processing
*For any* score update request with a cover_path parameter, the API should update the score's cover to use the provided path and return the updated score with the correct cover_path
**Validates: Requirements 2.2, 2.4, 3.1**

### Property 4: File Priority Handling
*For any* score update request with both cover_file and cover_path parameters, the API should prioritize the uploaded file over the path parameter
**Validates: Requirements 2.3**

### Property 5: Cover Path Validation and Format
*For any* cover path provided to the API, the system should validate the path exists and store it in a consistent relative format from the static directory
**Validates: Requirements 5.1, 5.3**

### Property 6: Form Initialization with Existing Covers
*For any* existing score with a cover path, when loading the edit form, the form should correctly populate the current cover path in the appropriate state
**Validates: Requirements 6.1, 3.3**

### Property 7: File Preservation During Updates
*For any* score cover update operation, the system should preserve existing cover files without automatic deletion
**Validates: Requirements 5.2**

### Property 8: Static File Accessibility
*For any* saved cover image, the file should be accessible via the static file serving endpoint
**Validates: Requirements 3.4**

### Property 9: Create and Update Consistency
*For any* cover handling operation, the system should handle covers consistently between score creation and score update operations
**Validates: Requirements 5.4**


## Error Handling

### Frontend Error Scenarios

1. **Cover Download Failure**
   - Scenario: Network error or invalid URL during cover download
   - Handling: Display error message, keep dialog open, allow retry
   - Message: "下载封面失败，请稍后重试"

2. **Form Submission Failure**
   - Scenario: API returns error during score update
   - Handling: Display error message, keep form data, allow correction
   - Message: "保存失败: {error_detail}"

3. **Invalid Cover Path**
   - Scenario: Cover path is empty or malformed
   - Handling: Prevent form submission, display validation error
   - Message: "封面路径无效"

### Backend Error Scenarios

1. **Missing Cover File**
   - Scenario: cover_path points to non-existent file
   - Handling: Log warning, accept update but set cover_path to null
   - Response: HTTP 200 with warning in response

2. **Invalid Path Format**
   - Scenario: cover_path contains invalid characters or absolute path
   - Handling: Normalize path or reject if cannot be normalized
   - Response: HTTP 400 with error message

3. **File System Error**
   - Scenario: Cannot access static directory or file
   - Handling: Log error, return HTTP 500
   - Response: HTTP 500 with generic error message

### Error Recovery Strategies

1. **Graceful Degradation**: If cover cannot be saved, allow score update to proceed without cover
2. **User Notification**: Always inform user of the outcome (success or failure)
3. **State Preservation**: Keep form data on error to allow user to retry
4. **Logging**: Log all errors for debugging and monitoring

## Testing Strategy

### Dual Testing Approach

This feature requires both unit tests and property-based tests to ensure comprehensive coverage:

- **Unit tests**: Verify specific examples, edge cases, and error conditions
- **Property tests**: Verify universal properties across all inputs
- Both are complementary and necessary for comprehensive coverage

### Unit Testing

Unit tests should focus on:

1. **Specific Examples**
   - Test cover selection with a known cover URL
   - Test form submission with specific cover path
   - Test API update with specific parameters

2. **Edge Cases**
   - Empty cover URL
   - Missing cover file
   - Invalid path formats
   - Concurrent cover updates

3. **Error Conditions**
   - Network failures during download
   - File system errors
   - Database errors
   - Invalid input validation

4. **Integration Points**
   - Frontend-backend communication
   - Database persistence
   - File system operations
   - Static file serving

### Property-Based Testing

Property tests should verify the correctness properties defined above using a minimum of 100 iterations per test. Each property test must reference its design document property using the tag format:

**Feature: auto-cover-save-fix, Property {number}: {property_text}**

#### Testing Framework

For this Python/FastAPI backend with Vue.js frontend:
- **Backend**: Use `hypothesis` for property-based testing
- **Frontend**: Use `fast-check` for property-based testing

#### Property Test Configuration

Each property test should:
- Run minimum 100 iterations
- Generate random but valid test data
- Reference the corresponding design property
- Verify the property holds for all generated inputs

#### Example Property Test Structure

```python
from hypothesis import given, strategies as st
import pytest

@given(
    cover_url=st.text(min_size=10, max_size=200),
    score_id=st.integers(min_value=1, max_value=1000)
)
def test_property_3_api_cover_path_processing(cover_url, score_id):
    """
    Feature: auto-cover-save-fix, Property 3: API Cover Path Processing

    For any score update request with a cover_path parameter,
    the API should update the score's cover and return the correct path.
    """
    # Test implementation
    pass
```

### Test Coverage Goals

- **Unit Test Coverage**: Minimum 80% code coverage
- **Property Test Coverage**: All 9 correctness properties must have corresponding tests
- **Integration Test Coverage**: Cover all user workflows end-to-end
- **Edge Case Coverage**: All identified edge cases must be tested

### Testing Priorities

1. **Critical Path**: Cover selection → Form submission → Database update (Property 1-3)
2. **Data Integrity**: Path validation and format consistency (Property 5)
3. **File Management**: File preservation and accessibility (Property 7-8)
4. **Consistency**: Create/update behavior consistency (Property 9)
5. **Error Handling**: All error scenarios from Error Handling section

### Manual Testing Checklist

While automated tests cover most scenarios, manual testing should verify:

1. Visual confirmation of cover selection in UI
2. Cover display in score list after save
3. Cover display in detail view
4. Cover display when re-editing score
5. User-friendly error messages in Chinese
6. Success confirmation messages

## Implementation Notes

### Frontend Implementation

1. **State Management Fix**
   - Ensure `currentFiles.cover_path` is updated when cover is selected
   - Clear `files.cover_file` when auto-cover is selected
   - Maintain state until form submission

2. **Form Data Preparation**
   - Include `cover_path` in FormData when no file uploaded
   - Ensure proper multipart/form-data encoding
   - Handle both create and update scenarios

3. **UI Feedback**
   - Show visual confirmation when cover is selected
   - Display "已存在" for existing covers
   - Show appropriate error messages

### Backend Implementation

1. **Parameter Handling**
   - Accept both `cover_file` and `cover_path` parameters
   - Prioritize uploaded file over path
   - Validate path format and existence

2. **Path Normalization**
   - Store paths in consistent relative format
   - Remove any absolute path components
   - Ensure paths are relative to static directory

3. **Error Handling**
   - Validate file existence before saving to database
   - Return appropriate HTTP status codes
   - Provide clear error messages

### Database Considerations

- The existing `cover_path` column in the `scores` table is sufficient
- No schema changes required
- Ensure proper indexing for performance

### File System Considerations

- Cover files are stored in `static/covers/` directory
- Files are named with UUID to prevent conflicts
- No automatic deletion of old covers (manual cleanup may be needed)

## Security Considerations

1. **Path Traversal Prevention**: Validate that cover_path does not contain `..` or absolute paths
2. **File Type Validation**: Ensure downloaded covers are valid image files
3. **Size Limits**: Respect existing file size limits for covers (5MB)
4. **URL Validation**: Validate cover URLs before downloading to prevent SSRF attacks

## Performance Considerations

1. **Cover Download**: Async download with timeout (30 seconds)
2. **File Storage**: Use UUID-based filenames to avoid conflicts
3. **Static File Serving**: Leverage FastAPI's StaticFiles for efficient serving
4. **Database Updates**: Single transaction for score update

## Deployment Considerations

1. **Backward Compatibility**: Existing scores without covers should continue to work
2. **Migration**: No database migration required
3. **Static Files**: Ensure static directory has proper permissions
4. **Monitoring**: Log cover download and save operations for debugging
