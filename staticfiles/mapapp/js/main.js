// main.js
// -------------------------
// This file acts as the main entry point for initializing the map application.
// It connects various modules together: map rendering, event logic, form handling,
// user onboarding, and account interactions.
// 
// Responsibilities:
// - Initialize the map and UI state
// - Bind global event listeners
// - Handle onboarding flow
// - Manage event re-fetching and map rendering

import * as MapModule from './map.js';
import * as EventsModule from './events.js';
import * as FormModule from './form.js';
import * as AccountModule from './account.js';
import { selectAndZoomToEvent } from './utils.js';
import { openOnboardingModal } from './onboarding.js';

let ignoreNextClick = false;

// Prevent reinitialization if already loaded
if (!window.__MAP_JS_INITIALIZED__) {
    window.__MAP_JS_INITIALIZED__ = true;

    // -----------------------------------
    // Set and expose global variables
    // -----------------------------------
    window.CURRENT_USER_ID = window.CURRENT_USER_ID;
    window.USER_IS_ADMIN = window.USER_IS_ADMIN;
    window.CENTER_EVENT_ID = window.CENTER_EVENT_ID;
    window.EVENTS_DATA = JSON.stringify(EventsModule.events);
    window.pulseTimeout = null;
    window.openOnboardingModal = openOnboardingModal;
    window.ONBOARDING_MODAL_URL = "/onboarding/";
    window.ONBOARDING_SUBMIT_URL = "/onboarding/submit/";

    // Expose commonly used functions
    window.selectAndZoomToEvent = selectAndZoomToEvent;
    window.openPopupWithZoom = MapModule.openPopupWithZoom;
    window.openAccountPopup = AccountModule.openAccountPopup;

    // -----------------------------------
    // Map and UI Initialization
    // -----------------------------------
    MapModule.initializeMap();

    // -----------------------------------
    // Global document click handler
    // Used to deselect marker if clicked outside marker/sidebar/popup
    // -----------------------------------
    $(document).on('click', function (e) {
        if (ignoreNextClick) {
            ignoreNextClick = false;
            return;
        }

        const clickedInsideSidebar = $(e.target).closest('.sidebar, .event-card').length > 0;
        const clickedOnMarker = $(e.target).closest('.mapboxgl-marker').length > 0;
        const clickedOnPopup = $(e.target).closest('.mapboxgl-popup').length > 0;
        const clickedOnMapboxControls = $(e.target).closest('.mapboxgl-ctrl').length > 0;

        if (!clickedInsideSidebar && !clickedOnMarker && !clickedOnPopup && !clickedOnMapboxControls) {
            if (window.pulseTimeout) clearTimeout(window.pulseTimeout);
    
            const activeMarker = Object.values(MapModule.markers).find(({ marker }) =>
                marker.getElement().classList.contains('pulse')
            )?.marker;
    
            MapModule.fadeOutSelection(activeMarker);
    
            // Collapse the sidebar — but do NOT reset form
            const sidebar = $('.sidebar-right');
            const panelBody = sidebar.find('.panel-body');
    
            if (panelBody.is(':visible')) {
                panelBody.slideUp(() => {
                    sidebar.addClass('collapsed');
                });
            }
    
            if (!map._geolocateControl || !map._geolocateControl._watchState || map._geolocateControl._watchState === 'OFF') {
                MapModule.resetToDefaultView();
            }
        }
    });

    // -----------------------------------
    // Custom event listeners
    // -----------------------------------
    document.addEventListener('highlightEventCard', (e) => {
        EventsModule.highlightExploreCard(e.detail.eventId);
    });

    document.addEventListener('renderMapMarkers', (e) => {
        const { events, preserveView = false } = e.detail;
        MapModule.renderMapMarkers(events, { preserveView });
    });

    document.addEventListener('clearEventHighlight', () => {
        EventsModule.removeExploreHighlight();
    });

    // -----------------------------------
    // DOM Ready: Initial rendering
    // -----------------------------------
    $(document).ready(() => {
        const isMobile = window.innerWidth <= 768;
    
        MapModule.renderMapMarkers(EventsModule.events, { preserveView: true });
        EventsModule.renderExploreEvents(EventsModule.events);
        $('.date-btn[data-range="all"]').addClass('active');
        EventsModule.filterAndDisplayEvents(); // Apply initial filters
        FormModule.resetForm();
        bindFormAndEventRefresh();
    

        $('#event-filter').select2({
            dropdownParent: $('.filter-toolbar'),
            dropdownPosition: isMobile ? 'above' : 'auto',
            minimumResultsForSearch: Infinity,
            width: '100%'
        });
    
        if (window.SHOW_ONBOARDING_AFTER_LOAD === "true") {
            console.log("🎓 Showing onboarding modal after signup...");
            openOnboardingModal();
        }
    });    

    // -----------------------------------
    // Onboarding launcher (manual trigger)
    // Handles closing account modal if open first
    // -----------------------------------
    $(document).off('click', '.launch-onboarding');
    $(document).on('click', '.launch-onboarding', function (e) {
        e.preventDefault();

        const accountOverlay = document.querySelector('.account-overlay');
        if (accountOverlay && typeof window.closeAccountPopup === 'function') {
            window.closeAccountPopup();
            setTimeout(() => {
                window.openOnboardingModal();
            }, 300);
        } else {
            window.openOnboardingModal();
        }
    });

    // -----------------------------------
    // Bindings for filters and buttons
    // -----------------------------------
    $('#event-search, #event-filter').on('input change', EventsModule.filterAndDisplayEvents);

    $('.date-btn').on('click', function () {
        $('.date-btn').removeClass('active');
        $(this).addClass('active');
        EventsModule.filterAndDisplayEvents();
    });

    // Sidebar toggle (left panel)
    $('.sidebar-left .slide-submenu').on('click', function () {
        $(this).closest('.sidebar-body').slideUp(() => $('.mini-submenu-left').fadeIn());
    });

    $('.mini-submenu-left').on('click', function () {
        $('.sidebar-left .sidebar-body').slideDown();
        $(this).hide();
    });

    // Event card click -> zoom into map marker
    $(document).on('click', '.event-card', function () {
        const eventId = Number($(this).data('event-id'));
        window.selectAndZoomToEvent(eventId, MapModule.markers);
    });

    // -----------------------------------
    // Fetch updated events and refresh map and list
    // Optionally center on a specific eventId
    // -----------------------------------
    window.fetchAndUpdateEvents = function (centerOnId = null, callback = null) {
        const center = MapModule.map.getCenter();
        const zoom = MapModule.map.getZoom();

        $.getJSON('/map/events-json/', function (data) {
            // Clear old markers
            for (const { marker } of Object.values(MapModule.markers)) {
                marker.remove();
            }
            Object.keys(MapModule.markers).forEach(key => delete MapModule.markers[key]);

            // Replace events in-place
            EventsModule.events.length = 0;
            EventsModule.events.push(...data);

            // Rerender everything
            MapModule.renderMapMarkers(EventsModule.events, { preserveView: true });
            EventsModule.renderExploreEvents(EventsModule.events);

            // Optionally re-center on event
            if (centerOnId && MapModule.markers[centerOnId]) {
                MapModule.openPopupWithZoom(
                    MapModule.markers[centerOnId].marker,
                    MapModule.markers[centerOnId].event
                );
            }

            if (typeof callback === 'function') callback();
        });
    };

    /**
     * Binds form event listeners and passes in the refresh callback
     */
    function bindFormAndEventRefresh() {
        FormModule.bindFormEvents(window.fetchAndUpdateEvents);
    }

    // -----------------------------------
    // Initialize account sidebar logic
    // -----------------------------------
    AccountModule.bindAccountEvents();

    // -----------------------------------
    // Listen for re-filtering when user interests are updated
    // -----------------------------------
    window.addEventListener('filterEventsNow', (e) => {
        const preserveView = e?.detail?.preserveView === true;
        EventsModule.filterAndDisplayEvents({ preserveView });
    });
}
