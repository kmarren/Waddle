// utils.js
// -------------------------
// Utility functions for event state checks and map interactions.
// These are used across modules like map.js, account.js, and events.js.

/**
 * Checks if a given event ID is in the user's saved events list.
 * 
 * @param {number} eventId - ID of the event to check
 * @param {Array<number>} savedEventIds - Array of saved event IDs
 * @returns {boolean} - True if the event is saved, false otherwise
 */
export function isSaved(eventId, savedEventIds) {
    return savedEventIds.includes(eventId);
}

/**
 * Selects a specific event marker by ID and zooms into it on the map.
 * 
 * @param {number} eventId - The ID of the event to focus on
 * @param {Object} markers - All current map markers, keyed by event ID
 */
export function selectAndZoomToEvent(eventId, markers) {
    const markerEntry = markers?.[eventId];

    if (!markerEntry) {
        console.warn("❌ Marker not found for event ID:", eventId);
        return;
    }

    if (typeof window.openPopupWithZoom === 'function') {
        window.openPopupWithZoom(markerEntry.marker, markerEntry.event);
    } else {
        console.warn("❌ openPopupWithZoom is not defined.");
    }
}