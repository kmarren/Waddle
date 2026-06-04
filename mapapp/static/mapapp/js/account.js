// account.js
// -------------------------
// This module handles the account modal, which includes:
// - viewing and updating user interests (Select2 + autosave)
// - saved event management (save/unsave buttons)
// - jumping to events on the map
// - changing the user password (with validation + strength meter)

/**
 * Opens the account modal and hides sidebars while active.
 */
export function openAccountPopup() {
    if (document.querySelector('.account-overlay')) return;

    fetch(window.ACCOUNT_MODAL_URL)
        .then(res => res.text())
        .then(html => {
            const overlay = document.createElement('div');
            overlay.className = 'account-overlay';
            overlay.innerHTML = html;
            document.body.appendChild(overlay);

            void overlay.offsetWidth; // trigger reflow for animation
            overlay.classList.add('fade-in');

            document.querySelector('.sidebar-left')?.classList.add('hidden');
            document.querySelector('.sidebar-right')?.classList.add('hidden');

            bindAccountEvents();
        })
        .catch(err => console.error('Error loading account modal:', err));
}

/**
 * Closes the account modal and restores the sidebars.
 */
export function closeAccountPopup() {
    const overlay = document.querySelector('.account-overlay');
    if (overlay) {
        $('#close-account-popup').text("Close");
        overlay.classList.remove('fade-in');
        overlay.classList.add('fade-out');
        setTimeout(() => {
            overlay.remove();
            document.querySelector('.sidebar-left')?.classList.remove('hidden');
            document.querySelector('.sidebar-right')?.classList.remove('hidden');
        }, 300);
    }
}

/**
 * Sets up event listeners and UI controls within the account modal.
 */
export function bindAccountEvents() {
    $(document).off('click', '#close-account-popup');
    $(document).on('click', '#close-account-popup', closeAccountPopup);

    const $interests = $('#interests-select');

    // Initialize Select2 for interest tag selection
    $interests.select2({
        placeholder: "Select up to 3 interests",
        maximumSelectionLength: 3,
        width: '100%',
        dropdownAutoWidth: true,
        closeOnSelect: true,
        dropdownParent: $('#interests-form'),
        minimumResultsForSearch: Infinity
    });

    if (!$interests.val() || $interests.val().length === 0) {
        $interests.val(['none']).trigger('change.select2');
    }

    // Handle interest tag changes and autosave
    $interests.on('change', function () {
        const selected = $(this).val() || [];

        if (selected.includes('none') && selected.length > 1) {
            $(this).val(['none']).trigger('change.select2');
            autoSaveInterests();
            return;
        }

        if (selected.length === 0) {
            $(this).val(['none']).trigger('change.select2');
            autoSaveInterests();
            return;
        }

        if (selected.length > 5) {
            selected.pop();
            $(this).val(selected).trigger('change.select2');
            Toastify({
                text: "⚠️ You can only select up to 3 interests.",
                duration: 3000,
                gravity: "bottom",
                position: "right",
                backgroundColor: "#ffc107",
                close: true
            }).showToast();
            return;
        }

        autoSaveInterests();
    });

    /**
     * Sends updated interest tags to the backend and updates global filters.
     */
    function autoSaveInterests() {
        const formData = $('#interests-form').serialize();

        $.ajax({
            type: 'POST',
            url: window.UPDATE_INTERESTS_URL,
            data: formData,
            headers: { 'X-CSRFToken': window.CSRF_TOKEN },
            success: () => {
                $('#close-account-popup').text("Save and Close");

                const selected = $('#interests-select').val() || [];
                if (selected.includes('none')) {
                    window.USER_INTEREST_TAG_IDS = [];
                } else {
                    window.USER_INTEREST_TAG_IDS = selected.map(id => parseInt(id));
                }

                if ($('#event-filter').val() === 'recommended') {
                    window.dispatchEvent(new CustomEvent('filterEventsNow', {
                        detail: { preserveView: true }
                    }));
                }
            }
        });
    }

    // Jump to event on the map when clicked in saved events
    $(document).on('click', '.jump-to-event', function (e) {
        e.preventDefault();
        const eventId = $(this).data('event-id');
        closeAccountPopup();
    
        // Clear filters and reset UI
        $('#event-filter').val('all').trigger('change.select2');
        $('#event-search').val('');
        $('.date-btn').removeClass('active');
        $('.date-btn[data-range="all"]').addClass('active');
    
        setTimeout(() => {
            window.fetchAndUpdateEvents(eventId, () => {
                // Let renderMapMarkers handle correct placement
                window.selectAndZoomToEvent(eventId, window.markers);
            });
        }, 350);
    });
    
}

// -------------------------
// Save/Unsave Event Logic
// -------------------------

$(document).off('click', '.save-event-btn');
$(document).on('click', '.save-event-btn', function () {
    const button = $(this);
    const eventId = parseInt(button.data('id'));

    $.post(window.TOGGLE_SAVE_EVENT_URL, {
        event_id: eventId,
        csrfmiddlewaretoken: window.CSRF_TOKEN
    }, function (response) {
        const isSaved = response.status === 'saved';

        if (isSaved && !window.SAVED_EVENT_IDS.includes(eventId)) {
            window.SAVED_EVENT_IDS.push(eventId);
        } else if (!isSaved) {
            const idx = window.SAVED_EVENT_IDS.indexOf(eventId);
            if (idx !== -1) window.SAVED_EVENT_IDS.splice(idx, 1);
        }

        updateSaveButtons(eventId, isSaved);
        refreshSavedEventsInModal();

        Toastify({
            text: isSaved ? "❤️ Event saved!" : "🗑️ Event removed.",
            duration: 3000,
            gravity: "bottom",
            position: "right",
            close: true,
            style: { background: isSaved ? "#28a745" : "#6c757d" }
        }).showToast();
    });
});

$(document).off('click', '.unsave-btn');
$(document).on('click', '.unsave-btn', function () {
    const eventId = parseInt($(this).data('id'));

    $.post(window.TOGGLE_SAVE_EVENT_URL, {
        event_id: eventId,
        csrfmiddlewaretoken: window.CSRF_TOKEN
    }, function (response) {
        if (response.status === 'removed') {
            const idx = window.SAVED_EVENT_IDS.indexOf(eventId);
            if (idx !== -1) window.SAVED_EVENT_IDS.splice(idx, 1);

            const item = $(`.saved-event-item[data-event-id="${eventId}"]`);
            item.fadeOut(300, function () {
                item.remove();
                if ($('#saved-events-list .saved-event-item').length === 0) {
                    $('#saved-events-list').append('<li>No events saved.</li>');
                }
            });

            updateSaveButtons(eventId, false);

            Toastify({
                text: "🗑️ Event removed.",
                duration: 3000,
                gravity: "bottom",
                position: "right",
                close: true,
                style: { background: "#6c757d" }
            }).showToast();
        }
    });
});

/**
 * Updates the save/unsave buttons for a given event.
 */
function updateSaveButtons(eventId, isSaved) {
    const text = isSaved ? 'Unsave' : 'Save';
    const btnClass = isSaved ? 'btn-danger' : 'btn-success';

    $(`.save-event-btn[data-id="${eventId}"]`).each(function () {
        $(this).removeClass('btn-success btn-danger').addClass(btnClass).text(text);
    });
}

/**
 * Refreshes the saved event list inside the modal.
 */
function refreshSavedEventsInModal() {
    $.get(window.ACCOUNT_MODAL_URL, function (html) {
        const temp = document.createElement('div');
        temp.innerHTML = html;

        const newList = temp.querySelector('#profile-tab ul');
        const currentList = document.querySelector('#profile-tab ul');

        if (newList && currentList) {
            currentList.innerHTML = newList.innerHTML;
            bindAccountEvents(); // rebind handlers after DOM update
        }
    });
}

// -------------------------
// Password Change Logic
// -------------------------

$(document).off('submit', '#trigger-password-change');
$(document).on('submit', '#trigger-password-change', function (e) {
    e.preventDefault();
    $('#account-info-section').hide();
    $('#password-change-form').show();
});

$(document).off('submit', '#password-change-ajax');
$(document).on('submit', '#password-change-ajax', function (e) {
    e.preventDefault();
    const formData = $(this).serialize();
    const $alertBox = $('#password-change-alert');

    $.ajax({
        type: 'POST',
        url: '/account/change-password/',
        data: formData,
        headers: { 'X-CSRFToken': window.CSRF_TOKEN },
        success: () => {
            $alertBox
                .removeClass('alert-danger')
                .addClass('alert alert-success fade-in')
                .html('✅ Password changed successfully!')
                .show();

            $('#password-change-ajax')[0].reset();
            setTimeout(() => {
                $alertBox.fadeOut();
                $('#password-change-form').hide();
                $('#account-info-section').show();
            }, 3000);
        },
        error: (xhr) => {
            const errors = xhr.responseJSON?.errors || ['Something went wrong.'];
            $alertBox
                .removeClass('alert-success')
                .addClass('alert alert-danger fade-in')
                .html(errors.map(e => `<div>${e}</div>`).join(''))
                .show();
        }
    });
});

// -------------------------
// Password Strength Meter
// -------------------------

$(document).on('input', 'input[name="new_password1"]', function () {
    const value = $(this).val();
    const strengthBar = $('#account-password-strength .bar');

    let score = 0;
    if (value.length >= 8) score++;
    if (/[A-Z]/.test(value) && /[a-z]/.test(value)) score++;
    if (/\d/.test(value)) score++;
    if (/[\W_]/.test(value)) score++;

    let width = '0%';
    let color = '#dc3545';

    if (score <= 1) {
        width = '25%';
        color = '#dc3545'; // red
    } else if (score === 2) {
        width = '50%';
        color = '#ffc107'; // yellow
    } else if (score >= 3) {
        width = '100%';
        color = '#28a745'; // green
    }

    strengthBar.css({ width, backgroundColor: color });
});
