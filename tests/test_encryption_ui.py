"""Selenium tests for the Storage Encryption UI."""

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


BASE_URL = "http://localhost:8765/index.html"


def select_profile(driver, profile_id):
    """Select a profile radio button by profile id."""
    radio = driver.find_element(
        By.CSS_SELECTOR, f'input[type="radio"][value="{profile_id}"]'
    )
    radio.click()


def toggle_level(driver, level_id):
    """Click a level option to toggle it."""
    option = driver.find_element(
        By.CSS_SELECTOR, f'.level-option[data-level-id="{level_id}"]'
    )
    option.click()


def get_level_checkbox(driver, level_id):
    """Get the checkbox input for a level."""
    return driver.find_element(
        By.CSS_SELECTOR, f'input[type="checkbox"][data-level="{level_id}"]'
    )


def is_level_disabled(driver, level_id):
    """Check if a level option is visually disabled."""
    option = driver.find_element(
        By.CSS_SELECTOR, f'.level-option[data-level-id="{level_id}"]'
    )
    return "disabled" in option.get_attribute("class")


def toggle_auth_method(driver, method_id):
    """Click an auth method option to toggle it."""
    option = driver.find_element(
        By.CSS_SELECTOR, f'.auth-method-option[data-auth-method-id="{method_id}"]'
    )
    option.click()


def get_auth_method_checkbox(driver, method_id):
    """Get the checkbox input for an auth method."""
    return driver.find_element(
        By.CSS_SELECTOR, f'input[type="checkbox"][data-auth-method="{method_id}"]'
    )


def toggle_recovery_account(driver, account_id):
    """Click a recovery account option to toggle it."""
    option = driver.find_element(
        By.CSS_SELECTOR, f'.recovery-option[data-recovery-account-id="{account_id}"]'
    )
    option.click()


def get_recovery_checkbox(driver, account_id):
    """Get the checkbox input for a recovery account."""
    return driver.find_element(
        By.CSS_SELECTOR, f'input[type="checkbox"][data-recovery-account="{account_id}"]'
    )


def wait_for_encryption_complete(driver, timeout=10):
    """Wait until encryption progress reaches 100%."""
    WebDriverWait(driver, timeout).until(
        lambda d: d.find_element(By.ID, "progress-text").text == "100%"
    )


class TestProfileSelection:
    """Tests for profile selection behavior."""

    def test_default_profile_preselected(self, driver):
        """The Default profile should be pre-selected on load."""
        radio = driver.find_element(
            By.CSS_SELECTOR, 'input[type="radio"][value="default"]'
        )
        assert radio.is_selected()

    def test_all_profiles_rendered(self, driver):
        """All four profiles should appear in the table."""
        rows = driver.find_elements(By.CSS_SELECTOR, "#profile-table-body tr")
        assert len(rows) == 4

    def test_select_encrypted_profile(self, driver):
        """Selecting the Work profile should show encrypted status."""
        select_profile(driver, "work")
        status_content = driver.find_element(By.ID, "status-content")
        assert "Encrypted" in status_content.text

    def test_select_unencrypted_profile(self, driver):
        """Selecting an unencrypted profile should show not-encrypted status."""
        select_profile(driver, "testing")
        status_content = driver.find_element(By.ID, "status-content")
        assert "Not encrypted" in status_content.text

    def test_encryption_status_visible_after_selection(self, driver):
        """Encryption status section should be visible after selecting a profile."""
        section = driver.find_element(By.ID, "encryption-status")
        assert "visible" in section.get_attribute("class")

    def test_active_levels_display_for_encrypted_profile(self, driver):
        """Work profile should show its active levels in the table."""
        row = driver.find_element(
            By.CSS_SELECTOR, 'tr[data-profile-id="work"] .active-levels'
        )
        text = row.text
        assert "Level 2" in text


class TestLevelMutualExclusivity:
    """Tests for level selection exclusivity logic."""

    def test_level0_disables_others(self, driver):
        """Selecting Level 0 should disable Levels 1, 2, and 3."""
        toggle_level(driver, 0)
        assert is_level_disabled(driver, 1)
        assert is_level_disabled(driver, 2)
        assert is_level_disabled(driver, 3)

    def test_level1_disables_level2(self, driver):
        """Selecting Level 1 should disable Level 2."""
        toggle_level(driver, 1)
        assert is_level_disabled(driver, 2)

    def test_level2_disables_level1(self, driver):
        """Selecting Level 2 should disable Level 1."""
        toggle_level(driver, 2)
        assert is_level_disabled(driver, 1)

    def test_level3_disables_others(self, driver):
        """Selecting Level 3 should disable Levels 0, 1, and 2."""
        toggle_level(driver, 3)
        assert is_level_disabled(driver, 0)
        assert is_level_disabled(driver, 1)
        assert is_level_disabled(driver, 2)

    def test_level3_disabled_when_others_selected(self, driver):
        """Level 3 should be disabled when any non-3 level is selected."""
        toggle_level(driver, 1)
        assert is_level_disabled(driver, 3)

    def test_level0_disabled_when_others_selected(self, driver):
        """Level 0 should be disabled when any non-zero level is selected."""
        toggle_level(driver, 1)
        assert is_level_disabled(driver, 0)

    def test_uncheck_reenables_levels(self, driver):
        """Unchecking Level 1 should re-enable Level 2."""
        toggle_level(driver, 1)
        assert is_level_disabled(driver, 2)
        # Uncheck Level 1
        toggle_level(driver, 1)
        assert not is_level_disabled(driver, 2)


class TestEncryptButtons:
    """Tests for encrypt button enable/disable behavior."""

    def test_buttons_disabled_without_level(self, driver):
        """Both encrypt buttons should be disabled when no level is selected."""
        btn_now = driver.find_element(By.ID, "btn-encrypt-now")
        btn_lazy = driver.find_element(By.ID, "btn-encrypt-lazy")
        assert not btn_now.is_enabled()
        assert not btn_lazy.is_enabled()

    def test_buttons_enabled_with_level(self, driver):
        """Both encrypt buttons should be enabled after selecting a level."""
        toggle_level(driver, 1)
        btn_now = driver.find_element(By.ID, "btn-encrypt-now")
        btn_lazy = driver.find_element(By.ID, "btn-encrypt-lazy")
        assert btn_now.is_enabled()
        assert btn_lazy.is_enabled()

    def test_buttons_disabled_during_encryption(self, driver):
        """Both encrypt buttons should be disabled while encryption is running."""
        toggle_level(driver, 1)
        driver.find_element(By.ID, "btn-encrypt-now").click()
        # Check immediately — buttons should be disabled
        btn_now = driver.find_element(By.ID, "btn-encrypt-now")
        btn_lazy = driver.find_element(By.ID, "btn-encrypt-lazy")
        assert not btn_now.is_enabled()
        assert not btn_lazy.is_enabled()

    def test_buttons_disabled_level3_without_auth(self, driver):
        """In Level 3 (Strict), buttons disabled when only 'None' auth is selected."""
        toggle_level(driver, 3)
        btn_now = driver.find_element(By.ID, "btn-encrypt-now")
        btn_lazy = driver.find_element(By.ID, "btn-encrypt-lazy")
        assert not btn_now.is_enabled()
        assert not btn_lazy.is_enabled()

    def test_buttons_enabled_level3_with_auth(self, driver):
        """In Level 3 (Strict), buttons enabled when a non-None auth method is selected."""
        toggle_level(driver, 3)
        toggle_auth_method(driver, "account")
        btn_now = driver.find_element(By.ID, "btn-encrypt-now")
        btn_lazy = driver.find_element(By.ID, "btn-encrypt-lazy")
        assert btn_now.is_enabled()
        assert btn_lazy.is_enabled()


class TestEncryptionProgress:
    """Tests for encryption progress simulation."""

    def test_progress_section_appears(self, driver):
        """Progress section should become visible when encryption starts."""
        toggle_level(driver, 1)
        driver.find_element(By.ID, "btn-encrypt-now").click()
        section = driver.find_element(By.ID, "progress-section")
        assert "visible" in section.get_attribute("class")

    def test_progress_reaches_100(self, driver):
        """Progress should reach 100% after encryption completes."""
        toggle_level(driver, 1)
        driver.find_element(By.ID, "btn-encrypt-now").click()
        wait_for_encryption_complete(driver)
        text = driver.find_element(By.ID, "progress-text").text
        assert text == "100%"

    def test_profile_marked_encrypted_after_completion(self, driver):
        """Profile should be marked as encrypted after encryption completes."""
        select_profile(driver, "testing")
        toggle_level(driver, 1)
        driver.find_element(By.ID, "btn-encrypt-now").click()
        wait_for_encryption_complete(driver)
        badge = driver.find_element(
            By.CSS_SELECTOR, 'tr[data-profile-id="testing"] .status-badge'
        )
        assert "encrypted" in badge.get_attribute("class")
        assert badge.text == "Encrypted"

    def test_lazy_encryption_works(self, driver):
        """Encrypt Lazily button should also trigger and complete encryption."""
        toggle_level(driver, 2)
        driver.find_element(By.ID, "btn-encrypt-lazy").click()
        wait_for_encryption_complete(driver)
        text = driver.find_element(By.ID, "progress-text").text
        assert text == "100%"

    def test_completion_message_shown(self, driver):
        """A completion message should appear after encryption finishes."""
        toggle_level(driver, 1)
        driver.find_element(By.ID, "btn-encrypt-now").click()
        wait_for_encryption_complete(driver)
        msg = driver.find_element(By.ID, "completion-message")
        assert "complete" in msg.text.lower()


class TestEncryptionStatusDisplay:
    """Tests for encryption status display in the table."""

    def test_preencrypted_profile_shows_levels(self, driver):
        """Work profile should display its encryption levels in the table."""
        row = driver.find_element(
            By.CSS_SELECTOR, 'tr[data-profile-id="work"] .active-levels'
        )
        assert "Level 2" in row.text

    def test_newly_encrypted_profile_updates_table(self, driver):
        """After encrypting a profile, the table should reflect the new status."""
        select_profile(driver, "guest")
        toggle_level(driver, 2)
        driver.find_element(By.ID, "btn-encrypt-now").click()
        wait_for_encryption_complete(driver)

        badge = driver.find_element(
            By.CSS_SELECTOR, 'tr[data-profile-id="guest"] .status-badge'
        )
        assert badge.text == "Encrypted"

        levels = driver.find_element(
            By.CSS_SELECTOR, 'tr[data-profile-id="guest"] .active-levels'
        )
        assert "Level 2" in levels.text


class TestAuthenticationMethods:
    """Tests for the Authentication Methods section."""

    def test_auth_section_hidden_no_level(self, driver):
        """Auth section should be hidden when no level is selected."""
        section = driver.find_element(By.ID, "auth-methods-section")
        assert "visible" not in section.get_attribute("class")

    def test_auth_section_hidden_level0(self, driver):
        """Auth section should be hidden when Level 0 is selected."""
        toggle_level(driver, 0)
        section = driver.find_element(By.ID, "auth-methods-section")
        assert "visible" not in section.get_attribute("class")

    def test_auth_section_visible_level1(self, driver):
        """Auth section should be visible when Level 1 is selected."""
        toggle_level(driver, 1)
        section = driver.find_element(By.ID, "auth-methods-section")
        assert "visible" in section.get_attribute("class")

    def test_auth_section_visible_level3(self, driver):
        """Auth section should be visible when Level 3 is selected."""
        toggle_level(driver, 3)
        section = driver.find_element(By.ID, "auth-methods-section")
        assert "visible" in section.get_attribute("class")

    def test_multiple_auth_methods_level1(self, driver):
        """In Level 1, multiple auth methods should be selectable."""
        toggle_level(driver, 1)
        toggle_auth_method(driver, "account")
        toggle_auth_method(driver, "primary-password")
        cb_account = get_auth_method_checkbox(driver, "account")
        cb_primary = get_auth_method_checkbox(driver, "primary-password")
        assert cb_account.is_selected()
        assert cb_primary.is_selected()

    def test_auth_methods_exclusive_level3(self, driver):
        """In Level 3 (Strict), selecting one auth method should deselect others."""
        toggle_level(driver, 3)
        toggle_auth_method(driver, "account")
        toggle_auth_method(driver, "primary-password")
        # Only primary-password should be selected now
        cb_account = get_auth_method_checkbox(driver, "account")
        cb_primary = get_auth_method_checkbox(driver, "primary-password")
        assert not cb_account.is_selected()
        assert cb_primary.is_selected()

    def test_none_deselects_others(self, driver):
        """Selecting 'None' should deselect all other auth methods."""
        toggle_level(driver, 1)
        toggle_auth_method(driver, "account")
        toggle_auth_method(driver, "hardware")
        # Now select None
        toggle_auth_method(driver, "none")
        cb_none = get_auth_method_checkbox(driver, "none")
        cb_account = get_auth_method_checkbox(driver, "account")
        cb_hardware = get_auth_method_checkbox(driver, "hardware")
        assert cb_none.is_selected()
        assert not cb_account.is_selected()
        assert not cb_hardware.is_selected()

    def test_selecting_other_deselects_none(self, driver):
        """Selecting any non-None auth method should deselect 'None'."""
        toggle_level(driver, 1)
        # None is default
        cb_none = get_auth_method_checkbox(driver, "none")
        assert cb_none.is_selected()
        # Select account
        toggle_auth_method(driver, "account")
        cb_none = get_auth_method_checkbox(driver, "none")
        assert not cb_none.is_selected()

    def test_auth_methods_reset_on_level_change(self, driver):
        """Auth methods should reset when the level changes."""
        toggle_level(driver, 1)
        toggle_auth_method(driver, "account")
        # Change level
        toggle_level(driver, 1)  # deselect level 1
        toggle_level(driver, 2)  # select level 2
        # Auth should be reset to "none"
        cb_none = get_auth_method_checkbox(driver, "none")
        cb_account = get_auth_method_checkbox(driver, "account")
        assert cb_none.is_selected()
        assert not cb_account.is_selected()


class TestAccountRecovery:
    """Tests for the Account Recovery section."""

    def test_recovery_section_hidden_no_level(self, driver):
        """Recovery section should be hidden when no level is selected."""
        section = driver.find_element(By.ID, "account-recovery-section")
        assert "visible" not in section.get_attribute("class")

    def test_recovery_section_hidden_level0(self, driver):
        """Recovery section should be hidden when Level 0 is selected."""
        toggle_level(driver, 0)
        section = driver.find_element(By.ID, "account-recovery-section")
        assert "visible" not in section.get_attribute("class")

    def test_recovery_section_visible_level2(self, driver):
        """Recovery section should be visible when Level 2 is selected."""
        toggle_level(driver, 2)
        section = driver.find_element(By.ID, "account-recovery-section")
        assert "visible" in section.get_attribute("class")

    def test_multiple_recovery_accounts_selectable(self, driver):
        """Multiple recovery accounts should be selectable at the same time."""
        toggle_level(driver, 1)
        toggle_recovery_account(driver, "firefox-account")
        toggle_recovery_account(driver, "google-account")
        toggle_recovery_account(driver, "email-backup")
        cb_ff = get_recovery_checkbox(driver, "firefox-account")
        cb_google = get_recovery_checkbox(driver, "google-account")
        cb_email = get_recovery_checkbox(driver, "email-backup")
        assert cb_ff.is_selected()
        assert cb_google.is_selected()
        assert cb_email.is_selected()
