// form.js
// -------------------------
// This module handles the event creation/editing form functionality,
// including form reset, populating form fields for editing, and submitting
// the form via AJAX.
//
// It also binds events for toggling the form panel.

// form.js
// -------------------------
import { events as currentEvents } from './events.js';

/**
 * Resets the event form to its default state.
 * - Clears all input fields.
 * - Resets the tags dropdown.
 * - Updates button text to default values.
 * - Hides any error messages.
 */
export function resetForm() {
    const form = $('#event-form')[0];
    form.reset();

    $('#id_tags').val(null).trigger('change');
    $('#submit-event-button').text('Submit Event');
    $('#toggle-create-form').text('+ Create New Event');
    $('#form-errors').hide();
    $('#id_event_id').val('');
}

/**
 * Closes the form panel with a slide-up animation.
 * - Collapses the sidebar.
 * - Resets the form after the animation completes.
 */
export function closeFormPanelWithAnimation() {
    const sidebar = $('.sidebar-right');
    const formPanel = sidebar.find('.panel-body');

    formPanel.slideUp(300, () => {
        sidebar.addClass('collapsed');
        resetForm();
    });
}

/**
 * Populates the form fields with the data of the selected event.
 * - Fills in all form fields with the event's details.
 * - Updates the form buttons and scrolls to the form panel.
 * @param {Object} event - The event object containing event details.
 */
export function bindFormEvents(fetchAndUpdateEvents) {
    const formPanel = $('.sidebar-right .panel-body');
    const formContainer = $('#event-form');


    // Initialize Select2 for the tags field
    $('#id_tags').select2({
        placeholder: "Select a tag",
        maximumSelectionLength: 1,
        width: '100%',
        dropdownAutoWidth: true,
        closeOnSelect: true,
        allowClear: true,
        minimumResultsForSearch: Infinity
    });


    // Set minimum date to today on page load
    document.addEventListener("DOMContentLoaded", () => {
        const dateInput = document.getElementById("id_date");
        if (dateInput) {
            const today = new Date();
            const localDate = new Date(today.getFullYear(), today.getMonth(), today.getDate()); // ⬅️ force local
            const formatted = localDate.toISOString().split('T')[0];
            dateInput.setAttribute("min", formatted);
        }
    });

    $('#close-form').on('click', () => {
        closeFormPanelWithAnimation();
    });


    $('#toggle-create-form').on('click', () => {
        const sidebar = $('.sidebar-right');
        const formPanel = sidebar.find('.panel-body');

        // Don't reset form here — it preserves whatever was there before
        if (formPanel.is(':visible')) {
            formPanel.slideUp(() => {
                sidebar.addClass('collapsed');
            });
        } else {
            sidebar.removeClass('collapsed');
            formPanel.slideDown(() => {
                formPanel.scrollTop(0)
            });
        }
    });




    $(document).on('click', '.edit-event', function () {
        const eventId = $(this).data('id');
        const event = currentEvents.find(e => e.id === eventId);
        if (!event) return;

        const sidebar = $('.sidebar-right'); // grab this
        sidebar.removeClass('collapsed');    // force uncollapse

        formPanel.css('display', 'block').hide().slideDown(() => {
            formPanel.scrollTop(0);
        });
        $('#id_title').val(event.title);
        $('#id_popup_description').val(event.popup_description);
        $('#id_date').val(event.date);
        $('#id_time').val(event.time);
        $('#id_location').val(event.location);
        $('#id_admission_cost').val(event.admission_cost);
        $('#id_link').val(event.link);
        $('#id_image_url').val(event.image_url || '');
        $('#id_event_id').val(event.id);
        $('#id_tags').val(event.tags).trigger('change');

        $('#submit-event-button').text('Save Edits');
        $('#toggle-create-form').text('Editing Event');
        $('#form-errors').hide();
        $('html, body').animate({ scrollTop: formPanel.offset().top }, 400);
    });

    /**
     * Validates an image URL to ensure it points to a valid image.
     * - Resolves `true` if the URL is valid or empty.
     * - Resolves `false` if the URL is invalid.
     * @param {string} url - The image URL to validate.
     * @returns {Promise<boolean>} - A promise that resolves to `true` or `false`.
     */
    function validateImageUrl(url) {
        return new Promise((resolve) => {
            if (!url || !url.trim()) return resolve(true); // Empty is fine

            const img = new Image();
            img.onload = () => resolve(true);
            img.onerror = () => resolve(false);

            // Strip surrounding spaces
            img.src = url.trim();
        });
    }

    formContainer.find('input[type="text"], textarea').each(function () {
        const input = $(this);
        const counter = input.closest('.form-group').find('.char-count');
        const max = parseInt(counter.data('max'), 10);

        input.on('input', function () {
            let val = input.val();
            if (val.length > max) {
                input.val(val.substring(0, max));
                counter.addClass('flash');
                setTimeout(() => counter.removeClass('flash'), 500);
            }
            counter.text(`${input.val().length} / ${max}`);
        });
    });


    formContainer.on('submit', async function (e) {
        const dateInput = document.getElementById("id_date");
        e.preventDefault();

        if (dateInput && dateInput.value) {
            const [year, month, day] = dateInput.value.split('-').map(Number);
            const selectedDate = new Date(year, month - 1, day); // local midnight
            const now = new Date();
            const today = new Date(now.getFullYear(), now.getMonth(), now.getDate()); // local midnight

            if (selectedDate < today) {
                Toastify({
                    text: "⛔ You cannot select a past date for your event.",
                    duration: 5000,
                    gravity: "top",
                    position: "center",
                    backgroundColor: "#cc0000",
                    close: true
                }).showToast();
                return;
            }
        }

        const selectedTags = $('#id_tags').val() || [];
        if (selectedTags.length > 1) {
            Toastify({
                text: "⚠️ Please select only one tag.",
                duration: 5000,
                gravity: "top",
                position: "center",
                backgroundColor: "#cc0000",
                close: true
            }).showToast();
            return;
        }

        const imageUrl = $('#id_image_url').val()?.trim();
        const isImageValid = await validateImageUrl(imageUrl);

        if (!isImageValid) {
            Toastify({
                text: "🖼️ Image could not be loaded. Please check that the URL is correct and publicly accessible.",
                duration: 5000,
                gravity: "top",
                position: "center",
                backgroundColor: "#cc0000",
                close: true
            }).showToast();
            return;
        }

        const isEdit = Boolean($('#id_event_id').val());
        const formData = $(this).serialize();

        $.ajax({
            type: 'POST',
            url: $(this).attr('action'),
            data: formData,
            dataType: 'json',
            success: function (response) {
                // Reset filters to "All"
                $('#event-filter').val('all').trigger('change.select2');
                $('#event-search').val('');
                $('.date-btn').removeClass('active');
                $('.date-btn[data-range="all"]').addClass('active');

                formPanel.slideUp(() => {
                    $('.sidebar-right').addClass('collapsed'); // properly collapse the sidebar
                    resetForm();
                });


                const toastMessage = isEdit
                    ? "✏️ Event updated successfully!"
                    : "✅ Event created successfully!";

                Toastify({
                    text: toastMessage,
                    duration: 5000,
                    gravity: "top",
                    position: "center",
                    close: true,
                    style: {
                        background: "#4CAF50"
                    }
                }).showToast();

                fetchAndUpdateEvents(response.event_id);
            },
            error: function (xhr) {
                let errorMessage = '';

                if (xhr.responseJSON && xhr.responseJSON.error) {
                    errorMessage = xhr.responseJSON.error;
                } else if (xhr.responseText) {
                    errorMessage = xhr.responseText;
                }

                console.error("🛑 Server Error:", errorMessage);

                let toastMessage = "❌ Something went wrong. Please fix the form and try again.";

                const lower = errorMessage.toLowerCase();

                if (lower.includes("location") && lower.includes("required")) {
                    toastMessage = "📍 You must select a valid location from the list.";
                } else if (lower.includes("inappropriate language") || lower.includes("profanity")) {
                    toastMessage = "⚠️ Please remove inappropriate language from your submission.";
                } else if (lower.includes("already exists")) {
                    toastMessage = "🚫 This event already exists with the same title, date, and location.";
                } else if (lower.includes("past date")) {
                    toastMessage = "⛔ You cannot select a past date for your event.";
                } else if (lower.includes("time-related text")) {
                    toastMessage = "⏰ Please only use time-realted text like '12:00 PM' or '3:30 PM'. Avoid phrases like 'in the morning' or 'afternoon'.";
                } else if (lower.includes("admission cost")) {
                    toastMessage = "💰 'Enter a valid admission cost like 'Free', '$5', or 'Donation'..";
                } else if (lower.includes("link") && lower.includes("inappropriate")) {
                    toastMessage = "🔞 This link contains inappropriate or unsafe content.";
                } else if (lower.includes("shortener") || lower.includes("shortened")) {
                    toastMessage = "⚠️ URL shorteners like bit.ly are not allowed. Please provide the full link.";
                } else if (lower.includes("valid link") || lower.includes("enter a valid link")) {
                    toastMessage = "🔗 Please enter a valid URL that starts with http or https.";
                } else if (lower.includes("image") && lower.includes("inappropriate")) {
                    toastMessage = "🖼️ Image URLs must not contain inappropriate content.";
                } else if (lower.includes("valid image url") || lower.includes("valid image link")) {
                    toastMessage = "🌐 Please enter a valid image URL starting with https and ending in .jpg, .png, etc.";
                }

                Toastify({
                    text: toastMessage,
                    duration: 5000,
                    gravity: "top",
                    position: "center",
                    backgroundColor: "#cc0000",
                    close: true
                }).showToast();
            }
        });
    });

    window.resetForm = resetForm;
}