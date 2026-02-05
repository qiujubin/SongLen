# Design Document

## Overview

This design addresses character encoding issues in Windows batch files and improves database initialization logic for the Songlen application. The solution focuses on proper UTF-8 handling in Windows command prompt and intelligent database state management.

## Architecture

The fix involves two main components:
1. **Enhanced Batch Scripts**: Improved character encoding handling and error management
2. **Smart Database Initializer**: Intelligent detection of existing database structures

## Components and Interfaces

### Batch Script Enhancements

**Encoding Management**:
- Set UTF-8 code page (65001) at script start
- Use ASCII alternatives for problematic Unicode characters
- Implement fallback display methods for critical messages

**Error Handling**:
- Capture and display meaningful error messages
- Provide troubleshooting guidance for common issues
- Implement graceful degradation when services fail

### Database Initializer Improvements

**State Detection**:
- Check database existence before creation attempts
- Verify table existence before schema operations
- Provide detailed status reporting

**Performance Optimization**:
- Skip unnecessary operations when structures exist
- Minimize database connection overhead
- Cache connection parameters

## Data Models

### Script Configuration
```python
@dataclass
class DatabaseConfig:
    host: str
    port: int
    user: str
    password: str
    database: str

@dataclass
class ServiceStatus:
    name: str
    running: bool
    port: Optional[int]
    process_id: Optional[int]
```

### Database State
```python
@dataclass
class DatabaseState:
    database_exists: bool
    tables_exist: bool
    connection_valid: bool
    schema_version: Optional[str]
```

## Error Handling

### Batch Script Error Scenarios
- **Missing Dependencies**: Clear messages with installation guidance
- **Port Conflicts**: Detection and resolution suggestions
- **Service Startup Failures**: Detailed error reporting with troubleshooting steps
- **Encoding Issues**: Fallback to ASCII representations

### Database Error Scenarios
- **Connection Failures**: PostgreSQL service status checks and guidance
- **Permission Issues**: Clear error messages about database access
- **Schema Conflicts**: Safe handling of existing table structures

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system-essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Character encoding consistency
*For any* text output from the batch script (success messages, error messages, progress indicators), all Chinese characters should display correctly in the Windows command prompt without encoding errors
**Validates: Requirements 1.1, 1.2, 1.3**

### Property 2: Database state detection accuracy
*For any* database state (existing database, existing tables, clean state), the Database_Initializer should correctly detect the current state and provide appropriate status messages
**Validates: Requirements 2.4**

### Property 3: Service management completeness
*For any* combination of running services (backend, frontend, database), the Batch_Script should accurately detect service status, handle failures gracefully, and completely clean up all processes during shutdown
**Validates: Requirements 3.1, 3.2, 3.3, 3.4**

### Property 4: Performance optimization consistency
*For any* system state where dependencies or services already exist, the startup process should skip redundant operations and complete efficiently
**Validates: Requirements 4.4**

## Error Handling

### Batch Script Error Scenarios
- **Missing Dependencies**: Clear messages with installation guidance
- **Port Conflicts**: Detection and resolution suggestions
- **Service Startup Failures**: Detailed error reporting with troubleshooting steps
- **Encoding Issues**: Fallback to ASCII representations

### Database Error Scenarios
- **Connection Failures**: PostgreSQL service status checks and guidance
- **Permission Issues**: Clear error messages about database access
- **Schema Conflicts**: Safe handling of existing table structures

## Testing Strategy

### Unit Tests
- Database connection validation
- Table existence checking
- Configuration parsing
- Error message formatting
- Specific examples: existing database handling, missing dependency scenarios, service reuse cases

### Property Tests
- Character encoding consistency across all script outputs
- Database state detection across all possible database configurations
- Service management across all service state combinations
- Performance optimization across all system states

Both unit tests and property tests will be implemented using Python's unittest framework and Hypothesis for property-based testing. Each property test will run a minimum of 100 iterations to ensure comprehensive coverage.
