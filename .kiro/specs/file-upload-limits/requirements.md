# Requirements Document

## Introduction

为 Songlen 应用添加文件上传大小限制功能，防止用户上传过大的文件导致服务器存储空间耗尽、上传时间过长或影响应用性能。该功能需要在前端和后端同时实现验证，提供清晰的错误提示。

## Glossary

- **Upload_System**: 文件上传处理系统，包括前端上传组件和后端接收处理逻辑
- **File_Size_Limit**: 针对不同文件类型设定的最大允许上传大小
- **Cover_Image**: 歌曲封面图片文件
- **Sheet_File**: 简谱文件（图片或 PDF 格式）
- **Audio_File**: 音频文件（原曲、伴奏、示范）
- **User**: 使用 Songlen 应用上传文件的用户

## Requirements

### Requirement 1: 文件大小限制配置

**User Story:** 作为系统管理员，我希望为不同类型的文件设置合理的大小限制，以便平衡用户体验和服务器资源。

#### Acceptance Criteria

1. THE Upload_System SHALL enforce a maximum file size of 5MB for Cover_Image files
2. THE Upload_System SHALL enforce a maximum file size of 10MB for Sheet_File files
3. THE Upload_System SHALL enforce a maximum file size of 50MB for Audio_File files
4. THE Upload_System SHALL validate file sizes in both frontend and backend

### Requirement 2: 前端文件大小验证

**User Story:** 作为用户，我希望在选择文件时立即知道文件是否超过大小限制，以便快速调整而不必等待上传失败。

#### Acceptance Criteria

1. WHEN a User selects a file that exceeds the size limit, THEN THE Upload_System SHALL prevent the file from being added to the upload queue
2. WHEN a User selects a file that exceeds the size limit, THEN THE Upload_System SHALL display a clear error message indicating the file type, current size, and maximum allowed size
3. WHEN a User selects a file within the size limit, THEN THE Upload_System SHALL accept the file and allow upload to proceed
4. THE Upload_System SHALL display file size information in a human-readable format (KB, MB)

### Requirement 3: 后端文件大小验证

**User Story:** 作为系统管理员,我希望后端也验证文件大小，以防止恶意用户绕过前端验证上传超大文件。

#### Acceptance Criteria

1. WHEN the backend receives a file upload request, THEN THE Upload_System SHALL validate the file size before processing
2. IF a file exceeds the size limit, THEN THE Upload_System SHALL reject the upload and return an HTTP 413 (Payload Too Large) status code
3. IF a file exceeds the size limit, THEN THE Upload_System SHALL return a JSON error response with details about the violation
4. WHEN a file is within the size limit, THEN THE Upload_System SHALL process the upload normally

### Requirement 4: 用户友好的错误提示

**User Story:** 作为用户，我希望收到清晰的错误提示，告诉我如何解决文件过大的问题。

#### Acceptance Criteria

1. WHEN a file size validation fails, THEN THE Upload_System SHALL display the actual file size and the maximum allowed size
2. WHEN a file size validation fails, THEN THE Upload_System SHALL provide actionable suggestions (e.g., "请压缩图片后重试" or "请选择较小的文件")
3. THE Upload_System SHALL display error messages in Chinese for consistency with the application
4. THE Upload_System SHALL use Element Plus message components for error display in the frontend

### Requirement 5: 多文件上传场景处理

**User Story:** 作为用户，当我同时上传多个文件时，我希望系统能够分别验证每个文件，并明确告知哪些文件有问题。

#### Acceptance Criteria

1. WHEN a User uploads multiple files in a single form submission, THEN THE Upload_System SHALL validate each file independently
2. IF any file exceeds its size limit, THEN THE Upload_System SHALL prevent the entire form submission
3. WHEN validation fails for multiple files, THEN THE Upload_System SHALL display all validation errors together
4. THE Upload_System SHALL allow partial file replacement (e.g., user can keep valid files and only replace invalid ones)
