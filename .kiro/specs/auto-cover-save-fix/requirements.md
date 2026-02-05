# Requirements Document

## Introduction

修复 Songlen 应用中自动获取封面功能的保存问题。当前用户可以成功使用自动获取封面功能从网易云音乐搜索并选择封面，但在点击保存后，封面并未实际更新到歌曲记录中，仍然显示为空白封面。该问题影响用户体验，需要确保自动获取的封面能够正确保存并显示。

## Glossary

- **Auto_Cover_System**: 自动获取封面功能系统，包括搜索、选择和保存封面的完整流程
- **Cover_Download_Service**: 后端封面下载服务，负责从网易云音乐下载封面图片到本地
- **Edit_Form**: 歌曲编辑表单，用户在此进行歌曲信息编辑和文件上传
- **Cover_Path**: 封面图片的存储路径，用于在数据库中记录封面位置
- **Score_Update_API**: 后端歌曲更新API端点，处理歌曲信息的修改请求
- **User**: 使用编辑功能的用户

## Requirements

### Requirement 1: 自动获取封面状态管理

**User Story:** 作为用户，我希望当我通过自动获取功能选择封面后，系统能够正确记录我的选择状态，以便在保存时使用正确的封面。

#### Acceptance Criteria

1. WHEN a User selects a cover through the auto-cover search dialog, THEN THE Auto_Cover_System SHALL update the current cover path in the form state
2. WHEN a User selects a cover, THEN THE Auto_Cover_System SHALL display visual confirmation that the cover has been selected
3. WHEN a User selects a cover, THEN THE Auto_Cover_System SHALL clear any previously uploaded cover file to avoid conflicts
4. THE Auto_Cover_System SHALL maintain the selected cover path until the form is submitted or the user makes a different selection

### Requirement 2: 封面路径传递和处理

**User Story:** 作为开发者，我需要确保前端正确传递自动获取的封面路径到后端，并且后端能够正确处理这个路径。

#### Acceptance Criteria

1. WHEN the Edit_Form is submitted with an auto-downloaded cover, THEN THE Auto_Cover_System SHALL include the cover_path parameter in the form data
2. WHEN the Score_Update_API receives a cover_path parameter, THEN THE Auto_Cover_System SHALL use this path as the cover for the score
3. WHEN both cover_file and cover_path are provided, THEN THE Score_Update_API SHALL prioritize the uploaded file over the path
4. WHEN only cover_path is provided (no uploaded file), THEN THE Score_Update_API SHALL use the provided path as the score's cover

### Requirement 3: 封面保存验证

**User Story:** 作为用户，我希望在保存歌曲后能够立即看到我选择的封面，确认保存操作成功。

#### Acceptance Criteria

1. WHEN a score is updated with an auto-downloaded cover, THEN THE Score_Update_API SHALL return the updated score with the correct cover_path
2. WHEN a User navigates back to the score list or detail view, THEN THE Auto_Cover_System SHALL display the newly saved cover
3. WHEN a User re-opens the edit form for a score with an auto-downloaded cover, THEN THE Edit_Form SHALL show the current cover as "已存在"
4. THE Auto_Cover_System SHALL ensure cover images are accessible via the static file serving endpoint

### Requirement 4: 错误处理和用户反馈

**User Story:** 作为用户，我希望当封面保存过程中出现问题时，系统能够给我清晰的错误提示，让我知道如何解决问题。

#### Acceptance Criteria

1. IF the auto-downloaded cover file is missing or corrupted, THEN THE Score_Update_API SHALL return a clear error message
2. IF the cover_path parameter is invalid or points to a non-existent file, THEN THE Score_Update_API SHALL handle the error gracefully
3. WHEN cover saving fails, THEN THE Auto_Cover_System SHALL display a user-friendly error message in Chinese
4. WHEN cover saving succeeds, THEN THE Auto_Cover_System SHALL display a success confirmation message

### Requirement 5: 数据一致性保证

**User Story:** 作为系统管理员，我需要确保封面数据在数据库和文件系统之间保持一致，避免出现数据不匹配的情况。

#### Acceptance Criteria

1. WHEN a score's cover_path is updated, THEN THE Score_Update_API SHALL verify the file exists before saving to database
2. WHEN updating a score with a new cover, THEN THE Auto_Cover_System SHALL preserve the old cover file (no automatic deletion)
3. THE Score_Update_API SHALL ensure cover_path values are stored in a consistent format (relative paths from static directory)
4. THE Auto_Cover_System SHALL handle both new score creation and existing score updates consistently

### Requirement 6: 前后端数据同步

**User Story:** 作为开发者，我需要确保前端表单状态与后端数据库状态保持同步，避免用户界面显示错误信息。

#### Acceptance Criteria

1. WHEN loading an existing score for editing, THEN THE Edit_Form SHALL correctly populate the current cover path
2. WHEN a User selects an auto-downloaded cover, THEN THE Edit_Form SHALL update the display to show the new cover selection
3. WHEN the form is submitted successfully, THEN THE Edit_Form SHALL reflect the updated cover state
4. THE Edit_Form SHALL distinguish between uploaded files, auto-downloaded covers, and existing covers in the user interface
