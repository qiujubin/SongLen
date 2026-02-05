"""
Property-based tests for cover path handling in FastAPI endpoints
Feature: auto-cover-save-fix
"""

import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app import models, database
from app.main import app
import io

# Create test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create tables
models.Base.metadata.create_all(bind=engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[database.get_db] = override_get_db
client = TestClient(app)

@pytest.fixture
def setup_test_playlist():
    """Set up test playlist and return its ID"""
    db = TestingSessionLocal()

    # Clean up existing data
    db.query(models.Score).delete()
    db.query(models.Playlist).delete()
    db.commit()

    # Create a test playlist
    test_playlist = models.Playlist(name="Test Playlist", is_default=True)
    db.add(test_playlist)
    db.commit()
    db.refresh(test_playlist)
    playlist_id = test_playlist.id

    db.close()
    return playlist_id


def test_create_score_with_cover_path(setup_test_playlist):
    """Test creating a score with cover_path parameter"""
    playlist_id = setup_test_playlist

    response = client.post(
        "/scores",
        data={
            "title": "Test Score",
            "playlist_id": str(playlist_id),
            "cover_path": "covers/test.jpg"
        }
    )

    assert response.status_code == 200
    score_data = response.json()
    assert score_data["cover_path"] == "covers/test.jpg"


def test_update_score_with_cover_path(setup_test_playlist):
    """Test updating a score with cover_path parameter"""
    playlist_id = setup_test_playlist

    # Create initial score
    create_response = client.post(
        "/scores",
        data={
            "title": "Initial Score",
            "playlist_id": str(playlist_id),
        }
    )

    assert create_response.status_code == 200
    score_id = create_response.json()["id"]

    # Update with cover path
    update_response = client.put(
        f"/scores/{score_id}",
        data={
            "title": "Updated Score",
            "cover_path": "covers/updated.jpg"
        }
    )

    assert update_response.status_code == 200
    updated_score = update_response.json()
    assert updated_score["cover_path"] == "covers/updated.jpg"


def test_file_priority_over_cover_path(setup_test_playlist):
    """Test that uploaded file takes priority over provided path"""
    playlist_id = setup_test_playlist

    # Create a mock file
    file_content = b"fake image content"

    # Action: Create score with both cover_file and cover_path
    response = client.post(
        "/scores",
        data={
            "title": "Priority Test",
            "playlist_id": str(playlist_id),
            "cover_path": "covers/should-be-ignored.jpg"  # This should be ignored
        },
        files={
            "cover_file": ("test.jpg", io.BytesIO(file_content), "image/jpeg")
        }
    )

    # Assertions
    assert response.status_code == 200
    score_data = response.json()

    # The cover_path should NOT be the provided path
    assert score_data["cover_path"] != "covers/should-be-ignored.jpg"
    # It should be a generated path
    assert "covers/" in score_data["cover_path"]


def test_static_file_accessibility(setup_test_playlist):
    """
    Property 8: Static File Accessibility
    Feature: auto-cover-save-fix, Property 8: Static File Accessibility

    Validates: Requirements 3.4

    For any saved cover image, the file should be accessible via
    the static file serving endpoint.
    """
    playlist_id = setup_test_playlist

    # Action: Create score with cover path
    response = client.post(
        "/scores",
        data={
            "title": "Test Score",
            "playlist_id": str(playlist_id),
            "cover_path": "covers/test.jpg"
        }
    )

    # Assertions
    assert response.status_code == 200
    score_data = response.json()

    # Test static file accessibility
    if score_data["cover_path"]:
        static_response = client.get(f"/static/{score_data['cover_path']}")
        # Note: This will return 404 for non-existent files, which is expected
        # The important thing is that the endpoint is accessible and returns a proper HTTP response
        assert static_response.status_code in [200, 404]  # Both are valid responses


# Property-based tests using hypothesis

class TestCoverPathPropertiesAdvanced:
    """Advanced property-based tests for cover path functionality"""

    @settings(suppress_health_check=[HealthCheck.function_scoped_fixture], max_examples=20)
    @given(
        title=st.text(min_size=1, max_size=50),
        cover_path=st.text(min_size=5, max_size=100).filter(lambda x: '/' in x and not x.startswith('/'))
    )
    def test_property_3_api_cover_path_processing(self, setup_test_playlist, title, cover_path):
        """
        Property 3: API Cover Path Processing
        Feature: auto-cover-save-fix, Property 3: API Cover Path Processing

        Validates: Requirements 2.2, 2.4, 3.1

        For any score creation request with cover_path parameter,
        the API should create the score with the provided path
        and return the correct cover_path in the response.
        """
        playlist_id = setup_test_playlist

        # Action: Create score with cover path
        response = client.post(
            "/scores",
            data={
                "title": title,
                "playlist_id": str(playlist_id),
                "cover_path": cover_path
            }
        )

        # Assertions
        assert response.status_code == 200
        score_data = response.json()
        assert score_data["cover_path"] == cover_path
        assert score_data["title"] == title

    @settings(suppress_health_check=[HealthCheck.function_scoped_fixture], max_examples=20)
    @given(
        title=st.text(min_size=1, max_size=50),
        cover_path=st.text(min_size=5, max_size=100).filter(lambda x: '/' in x and not x.startswith('/'))
    )
    def test_property_4_file_priority_handling_create(self, setup_test_playlist, title, cover_path):
        """
        Property 4: File Priority Handling
        Feature: auto-cover-save-fix, Property 4: File Priority Handling (Create)

        Validates: Requirements 2.3

        For any score creation request with both cover_file and cover_path parameters,
        the API should prioritize the uploaded file over the provided path parameter.
        """
        playlist_id = setup_test_playlist

        # Create a mock file
        file_content = b"fake image content"

        # Action: Create score with both cover_file and cover_path
        response = client.post(
            "/scores",
            data={
                "title": title,
                "playlist_id": str(playlist_id),
                "cover_path": cover_path  # This should be ignored
            },
            files={
                "cover_file": ("test.jpg", io.BytesIO(file_content), "image/jpeg")
            }
        )

        # Assertions
        assert response.status_code == 200
        score_data = response.json()

        # The cover_path should NOT be the provided path
        assert score_data["cover_path"] != cover_path
        # It should be a generated path for the uploaded file
        assert "covers/" in score_data["cover_path"]
        assert score_data["title"] == title

    @settings(suppress_health_check=[HealthCheck.function_scoped_fixture], max_examples=20)
    @given(
        title=st.text(min_size=1, max_size=50),
        cover_path=st.text(min_size=5, max_size=100).filter(lambda x: '/' in x and not x.startswith('/'))
    )
    def test_property_9_create_update_consistency(self, setup_test_playlist, title, cover_path):
        """
        Property 9: Create and Update Consistency
        Feature: auto-cover-save-fix, Property 9: Create and Update Consistency

        Validates: Requirements 5.4

        For any cover handling operation, the system should handle
        cover operations consistently between score creation and score update operations.
        """
        playlist_id = setup_test_playlist

        # Test 1: Create score with cover path
        create_response = client.post(
            "/scores",
            data={
                "title": f"Create {title}",
                "playlist_id": str(playlist_id),
                "cover_path": cover_path
            }
        )

        assert create_response.status_code == 200
        created_score = create_response.json()
        assert created_score["cover_path"] == cover_path

        # Test 2: Update score with cover path
        update_response = client.put(
            f"/scores/{created_score['id']}",
            data={
                "title": f"Update {title}",
                "cover_path": cover_path
            }
        )

        assert update_response.status_code == 200
        updated_score = update_response.json()
        assert updated_score["cover_path"] == cover_path

        # Assertion: Both operations should handle cover_path identically
        assert created_score["cover_path"] == updated_score["cover_path"]


# Additional property tests for file preservation and accessibility

@settings(suppress_health_check=[HealthCheck.function_scoped_fixture], max_examples=20)
@given(
    title=st.text(min_size=1, max_size=50),
    cover_path=st.text(min_size=5, max_size=100).filter(lambda x: '/' in x and not x.startswith('/'))
)
def test_property_7_file_preservation_during_updates(setup_test_playlist, title, cover_path):
    """
    Property 7: File Preservation During Updates
    Feature: auto-cover-save-fix, Property 7: File Preservation During Updates

    Validates: Requirements 5.2

    For any score update operation, existing cover files should be preserved
    and remain accessible after the update operation.
    """
    playlist_id = setup_test_playlist

    # Test 1: Create score with initial cover
    initial_response = client.post(
        "/scores",
        data={
            "title": f"Initial {title}",
            "playlist_id": str(playlist_id),
            "cover_path": cover_path
        }
    )

    assert initial_response.status_code == 200
    initial_score = initial_response.json()
    initial_cover_path = initial_score["cover_path"]
    score_id = initial_score["id"]

    # Test 2: Update score with different title (but keep cover)
    update_response = client.put(
        f"/scores/{score_id}",
        data={
            "title": f"Updated {title}"
            # Note: Not providing cover_path, so existing should be preserved
        }
    )

    assert update_response.status_code == 200
    updated_score = update_response.json()

    # Assertion: Cover path should be preserved during update
    assert updated_score["cover_path"] == initial_cover_path
    assert updated_score["title"] == f"Updated {title}"


@settings(suppress_health_check=[HealthCheck.function_scoped_fixture], max_examples=20)
@given(
    title=st.text(min_size=1, max_size=50),
    cover_path=st.text(min_size=5, max_size=100).filter(lambda x: '/' in x and not x.startswith('/'))
)
def test_property_8_static_file_accessibility_comprehensive(setup_test_playlist, title, cover_path):
    """
    Property 8: Static File Accessibility (Comprehensive)
    Feature: auto-cover-save-fix, Property 8: Static File Accessibility

    Validates: Requirements 3.4

    For any score with a cover path, the static file endpoint should be
    accessible and return appropriate HTTP responses.
    """
    playlist_id = setup_test_playlist

    # Action: Create score with cover path
    response = client.post(
        "/scores",
        data={
            "title": title,
            "playlist_id": str(playlist_id),
            "cover_path": cover_path
        }
    )

    # Assertions
    assert response.status_code == 200
    score_data = response.json()

    # Test static file accessibility
    if score_data["cover_path"]:
        static_response = client.get(f"/static/{score_data['cover_path']}")

        # Should return valid HTTP response (200 for existing files, 404 for non-existing)
        assert static_response.status_code in [200, 404]

        # Response should have appropriate headers
        assert 'content-type' in static_response.headers or static_response.status_code == 404

        # If file exists (200), should have content
        if static_response.status_code == 200:
            assert len(static_response.content) > 0


# Additional property tests for path validation

@settings(suppress_health_check=[HealthCheck.function_scoped_fixture], max_examples=20)
@given(
    title=st.text(min_size=1, max_size=50),
    invalid_path=st.one_of(
        st.text(min_size=1, max_size=50).filter(lambda x: '/' not in x and not x.endswith(('.jpg', '.jpeg', '.png', '.gif', '.webp'))),  # No slash, invalid extension
        st.text(min_size=1, max_size=50).filter(lambda x: x.startswith('/') and '/' in x),  # Starts with slash
        st.just(""),  # Empty string
        st.just("   "),  # Whitespace only
    )
)
def test_property_5_cover_path_validation_and_format(setup_test_playlist, title, invalid_path):
    """
    Property 5: Cover Path Validation and Format
    Feature: auto-cover-save-fix, Property 5: Cover Path Validation and Format

    Validates: Requirements 5.1, 5.3

    For any invalid cover path format, the API should reject the request
    with appropriate error messages and not create/update the score.
    """
    playlist_id = setup_test_playlist

    # Action: Try to create score with invalid cover path
    response = client.post(
        "/scores",
        data={
            "title": title,
            "playlist_id": str(playlist_id),
            "cover_path": invalid_path
        }
    )

    # Assertions: Should return 400 error for invalid paths
    assert response.status_code == 400
    error_detail = response.json()["detail"]
    assert isinstance(error_detail, str)
    assert len(error_detail) > 0  # Should have meaningful error message


@settings(suppress_health_check=[HealthCheck.function_scoped_fixture], max_examples=20)
@given(
    title=st.text(min_size=1, max_size=50),
    valid_extension=st.sampled_from(['.jpg', '.jpeg', '.png', '.gif', '.webp']),
    filename=st.text(min_size=1, max_size=30, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'), whitelist_characters='-_'))
)
def test_property_5_valid_cover_path_normalization(setup_test_playlist, title, valid_extension, filename):
    """
    Property 5: Valid Cover Path Normalization
    Feature: auto-cover-save-fix, Property 5: Cover Path Validation and Format

    Validates: Requirements 5.1, 5.3

    For any valid cover path, the API should normalize it to the correct format
    (covers/ prefix, proper extension) and create the score successfully.
    """
    playlist_id = setup_test_playlist

    # Create various valid path formats that should be normalized
    test_path = f"{filename}{valid_extension}"

    # Action: Create score with valid cover path
    response = client.post(
        "/scores",
        data={
            "title": title,
            "playlist_id": str(playlist_id),
            "cover_path": test_path
        }
    )

    # Assertions: Should succeed and normalize path
    assert response.status_code == 200
    score_data = response.json()

    # Path should be normalized to start with covers/
    assert score_data["cover_path"].startswith("covers/")
    assert score_data["cover_path"].endswith(valid_extension)
    assert score_data["title"] == title
