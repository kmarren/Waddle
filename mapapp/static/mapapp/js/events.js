// events.js
// -------------------------
// This module manages the event sidebar UI, event card rendering, filtering logic,
// fuzzy search, and interactions like deleting events or highlighting selected ones.
// 
// It communicates with the map module via custom events for marker rendering and selection.

import { closeFormPanelWithAnimation } from './form.js';

// Event data comes from the Django template and is parsed on page load
export let events = JSON.parse(window.EVENTS_DATA || "[]");

const isMobile = window.innerWidth <= 768;

/**
 * Renders a list of events in the left-hand explore panel.
 * Each event gets a card with edit/delete buttons (if user owns/admin),
 * and a save/unsave button.
 */
export function renderExploreEvents(filteredEvents) {
    const container = $('#explore-event-list').empty();

    if (filteredEvents.length === 0) {
        container.append('<div class="alert alert-info">No events found.</div>');
        return;
    }

    filteredEvents.forEach(event => {
        const saved = window.SAVED_EVENT_IDS.includes(event.id);
        const saveBtnHTML = `
            <button class="btn btn-sm save-event-btn ${saved ? 'btn-danger' : 'btn-success'}"
                    data-id="${event.id}">
                ${saved ? 'Unsave' : 'Save'}
            </button>
        `;

        let editControls = '';
        if (String(event.created_by) === window.CURRENT_USER_ID || window.USER_IS_ADMIN === "true") {
            editControls = `
                <div class="text-right">
                    <button class="btn btn-sm btn-warning edit-event" data-id="${event.id}">Edit</button>
                    <button class="btn btn-sm btn-danger delete-event" data-id="${event.id}">Delete</button>
                </div>
            `;
        }

        let mobileHTML = `
        <div class="event-card" data-event-id="${event.id}">
          <div class="event-card-inner">
            <h5>${event.title}</h5>
            <small>${event.date}, ${event.time}</small>
            ${event.location ? `<p class="location"><strong>Location:</strong> ${event.location}</p>` : ''}
            ${event.tag_names?.length ? `<p class="category"><strong>Category:</strong> ${event.tag_names[0]}</p>` : ''}
          </div>
        </div>
      `;


        let fullHTML = `
        <div class="event-card" data-event-id="${event.id}">
          <div class="event-card-inner">
            <h5>${event.title}</h5>
            <small>${event.date}, ${event.time}</small>
            <p>${event.popup_description}</p>
            ${event.location ? `<p class="location"><strong>Location:</strong> ${event.location}</p>` : ''}
            ${event.admission_cost ? `<p class="cost"><strong>Cost:</strong> ${event.admission_cost}</p>` : ''}
            ${event.tag_names?.length ? `<p class="category"><strong>Category:</strong> ${event.tag_names[0]}</p>` : ''}
            ${event.link ? `<a class="more-info" href="${event.link}" target="_blank">More Info</a>` : ''}
            ${editControls}
            ${saveBtnHTML}
          </div>
        </div>
      `;

        container.append(isMobile ? mobileHTML : fullHTML);
    });
}

/**
 * Highlights an event card in the list (e.g., when clicking a marker).
 * Also scrolls it to top and marks it visually as being viewed.
 */
export function highlightExploreCard(eventId) {
    $('.event-card').removeClass('highlighted');
    $('.viewing-badge').remove();

    const card = $(`.event-card[data-event-id="${eventId}"]`);
    card.addClass('highlighted');
    card.detach().prependTo('#explore-event-list');

    if (card.find('.highlight-frame').length === 0) {
        card.prepend('<div class="highlight-frame"></div>');
    }

    if (card.find('.viewing-badge').length === 0) {
        card.append('<span class="badge viewing-badge fade-in">Viewing</span>');
    }

    const listEl = document.getElementById('explore-event-list');

    if (listEl && card.length > 0) {
        // Scroll differently on mobile vs desktop
        if (window.innerWidth <= 768) {
            listEl.scrollTo({ left: 0, behavior: 'smooth' });
        } else {
            listEl.scrollTo({ top: 0, behavior: 'smooth' });
        }
    }
}

/**
 * Removes highlight from any previously focused card.
 */
export function removeExploreHighlight() {
    $('.event-card').removeClass('highlighted');
    $('.viewing-badge').remove();
}

/**
 * Filters events based on:
 * - date range (today, week, month)
 * - user-specific filters (my events, saved, recommended)
 * - keyword query (fuzzy search)
 * Then re-renders both the card list and map markers.
 */
export function filterAndDisplayEvents({ preserveView = false } = {}) {
    const query = $('#event-search').val().toLowerCase();
    const selectedRange = $('.date-btn.active').data('range');
    const selectedFilter = $('#event-filter').val();

    const now = new Date();
    const today = new Date(now.getFullYear(), now.getMonth(), now.getDate());

    let filtered = events.filter(e => {
        const [year, month, day] = e.date.split('-').map(Number);
        const eventDate = new Date(year, month - 1, day);


        if (eventDate < today) return false;

        if (selectedRange === 'today') {
            return eventDate.toDateString() === today.toDateString();
        }

        if (selectedRange === 'week') {
            const weekEnd = new Date(today);
            weekEnd.setDate(today.getDate() + 7);
            return eventDate <= weekEnd;
        }

        if (selectedRange === 'month') {
            const monthEnd = new Date(today.getFullYear(), today.getMonth() + 1, 0);
            return eventDate <= monthEnd;
        }

        return true; // 'all' or unspecified
    });

    // Additional user-driven filters
    if (selectedFilter === 'my') {
        filtered = filtered.filter(e => String(e.created_by) === window.CURRENT_USER_ID);
    } else if (selectedFilter === 'saved') {
        filtered = filtered.filter(e => window.SAVED_EVENT_IDS.includes(e.id));
    } else if (selectedFilter === 'recommended') {
        const interests = (window.USER_INTEREST_TAG_IDS || []);
        filtered = filtered.filter(e => e.tags.some(tagId => interests.includes(tagId)));
    } else if (selectedFilter === 'user_only' && window.USER_IS_ADMIN === "true") {
        filtered = filtered.filter(e => !window.ADMIN_IDS.includes(e.created_by));
    } else if (selectedFilter === 'admin_only' && window.USER_IS_ADMIN === "true") {
        filtered = filtered.filter(e => window.ADMIN_IDS.includes(e.created_by));
    }

    // Fuzzy search (title, description, popup, location)
    if (query.trim()) {
        const fuse = new Fuse(filtered, {
            keys: [
                { name: 'title', weight: 0.5 },
                { name: 'popup_description', weight: 0.3 },
                { name: 'location', weight: 0.1 },
            ],
            includeScore: true,
            threshold: 0.4,
        });

        filtered = fuse.search(query).map(result => result.item);
    }

    // Render cards and dispatch marker update
    renderExploreEvents(filtered);

    document.dispatchEvent(new CustomEvent('renderMapMarkers', {
        detail: { events: filtered, preserveView: true }
    }));
}

/**
 * Handles deletion of an event via AJAX.
 * Only admins or owners can delete.
 * Refreshes list and map after deletion.
 */
$(document).on('click', '.delete-event', function () {
    const eventId = $(this).data('id');

    if (!confirm('Are you sure you want to delete this event?')) return;

    $.ajax({
        url: `/event/${eventId}/delete/`,
        method: 'POST',
        headers: { 'X-CSRFToken': window.CSRF_TOKEN },
        success: () => {
            // Remove from local event cache
            events = events.filter(e => e.id !== eventId);

            // Also remove from saved list if it was saved
            const idx = window.SAVED_EVENT_IDS.indexOf(eventId);
            if (idx !== -1) {
                window.SAVED_EVENT_IDS.splice(idx, 1);
            }

            // Re-render sidebars and map
            closeFormPanelWithAnimation();

            setTimeout(() => {
                filterAndDisplayEvents({ preserveView: true });
            }, 350);

            // Refresh saved events in modal if open
            if (document.querySelector('.account-overlay')) {
                refreshSavedEventsInModal(); // this is already defined in account.js
            }

            $('#event-filter').val('all').trigger('change.select2');
            $('#event-search').val('');
            $('.date-btn').removeClass('active');
            $('.date-btn[data-range="all"]').addClass('active');

            filterAndDisplayEvents(); // Full reset

            Toastify({
                text: "🗑️ Event deleted successfully.",
                duration: 3000,
                gravity: "bottom",
                position: "right",
                backgroundColor: "#dc3545",
                close: true
            }).showToast();
        },
        error: (xhr) => {
            let msg = 'Failed to delete the event.';
            if (xhr.status === 403) msg = 'You are not authorized to delete this event.';

            Toastify({
                text: `❌ ${msg}`,
                duration: 3000,
                gravity: "bottom",
                position: "right",
                backgroundColor: "#dc3545",
                close: true
            }).showToast();
        }
    });
});

/**
 * Clears all filters (search, dropdowns, buttons) and resets the view.
 */
$(document).on('click', '#clear-filters', function (e) {
    e.preventDefault();

    $('#event-filter').val('all').trigger('change.select2'); // 👈 this line changed
    $('#event-search').val('');
    $('.date-btn').removeClass('active');
    $('.date-btn[data-range="all"]').addClass('active');

    filterAndDisplayEvents(); // Full reset
});