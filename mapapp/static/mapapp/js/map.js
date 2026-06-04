// map.js
// -------------------------
// This module handles:
// - Map initialization with 3D buildings (Mapbox GL JS)
// - Creation of event markers with category-based icons
// - Popup logic and UI highlighting for selected events
// - Event clustering logic (lightweight offset for overlapping markers)
//
// It manages global state variables like `map`, `markers`, `bounds`, and open popups.

import { isSaved } from './utils.js';

// -------------------------
// Global state
// -------------------------

export let map;                // Mapbox map instance
export let markers = {};       // { [eventId]: { marker, event } }
export let openPopups = [];    // Array of open mapboxgl.Popup instances
export let bounds = new mapboxgl.LngLatBounds(); // Bounding box for all current markers
let firstLoad = true;          // Flag to skip fitBounds on initial render

// -------------------------
// Marker Icon Assignment
// -------------------------

/**
 * Returns a custom marker icon URL for the event.
 * First checks tag IDs, then falls back to keyword-based detection.
 * Keyword categories include plural variations and common synonyms.
 */
function getMarkerImageForEvent(event) {
    const text = `${event.title || ''} ${event.popup_description || ''} ${event.description || ''}`.toLowerCase();

    // Tag ID-based marker lookup (prioritized)
    const tagMap = {
        1: '/static/mapapp/images/markers/marker_music.png',     // Live Music & Performance
        2: '/static/mapapp/images/markers/marker_theater.png',   // Art & Culture
        3: '/static/mapapp/images/markers/marker_lecture.png',   // Career & Professional Growth
        4: '/static/mapapp/images/markers/marker_health.png',    // Health & Wellness
        5: '/static/mapapp/images/markers/marker_lecture.png',   // Lectures & Speeches
        6: '/static/mapapp/images/markers/marker_housing.png',    // Social & Community
        7: '/static/mapapp/images/markers/marker_food.png',      // Food & Drink
        8: '/static/mapapp/images/markers/marker_basic.png',     // Miscellaneous
    };

    if (Array.isArray(event.tags)) {
        for (const tagId of event.tags) {
            if (tagMap[tagId]) return tagMap[tagId];
        }
    }

    // Keyword-based fallback logic
    const keywordCategories = [
        {
            keywords: [
                "food", "foods", "restaurant", "restaurants", "snack", "snacks", "lunch", "dinner", "meals",
                "meal", "bbq", "cookout", "pizza", "burgers", "bake sale", "coffee", "coffees",
                "refreshment", "refreshments", "drinks", "beverages", "potluck"
            ],
            icon: '/static/mapapp/images/markers/marker_food.png'
        },
        {
            keywords: [
                "music", "concert", "concerts", "band", "bands", "dj", "djs", "live performance", "orchestra",
                "choir", "jazz", "karaoke", "open mic", "performance", "performances"
            ],
            icon: '/static/mapapp/images/markers/marker_music.png'
        },
        {
            keywords: [
                "housing", "rent", "rents", "apartment", "apartments", "accommodation", "accommodations",
                "roommate", "roommates", "sublet", "sublets", "lease", "leases", "residence", "residences",
                "real estate", "housing fair"
            ],
            icon: '/static/mapapp/images/markers/marker_housing.png'
        },
        {
            keywords: [
                "health", "wellness", "mental health", "fitness", "yoga", "nutritions", "nutrition", "gym",
                "workout", "workouts", "meditation", "self-care", "therapy", "mindfulness", "exercise"
            ],
            icon: '/static/mapapp/images/markers/marker_health.png'
        },
        {
            keywords: [
                "workshop", "workshops", "lecture", "lectures", "talk", "talks", "seminar", "seminars", "speaker", "speakers",
                "discussion", "panel", "panels", "presentation", "presentations", "info session",
                "research", "career", "resumes", "resume", "internship", "internships", "job", "jobs"
            ],
            icon: '/static/mapapp/images/markers/marker_lecture.png'
        },
        {
            keywords: [
                "art", "arts", "culture", "cultural", "gallery", "galleries", "exhibit", "exhibition", "mural",
                "painting", "paintings", "craft", "crafts", "sculpture", "theater", "theatre", "drama", "acting",
                "stage", "broadway", "play", "plays", "comedy show", "comedy", "improv", "performance",
                "performances", "skit", "musical"
            ],
            icon: '/static/mapapp/images/markers/marker_theater.png'
        }
    ];

    for (const category of keywordCategories) {
        if (category.keywords.some(keyword => text.includes(keyword))) {
            return category.icon;
        }
    }

    return '/static/mapapp/images/markers/marker_basic.png';
}

// -------------------------
// Map Initialization
// -------------------------

/**
 * Initializes the Mapbox GL map with camera settings.
 * Adds a 3D building extrusion layer once the map style is loaded.
 */
export function initializeMap() {
    mapboxgl.accessToken = window.MAPBOX_ACCESS_TOKEN;

    map = new mapboxgl.Map({
        container: 'map',
        style: 'mapbox://styles/mapbox/streets-v12',
        center: [-81.0348, 33.9948],
        zoom: 16.2,
        pitch: 60,
        bearing: -30,
        antialias: true
    });

    map.on('style.load', () => {
        map.jumpTo({
            center: [-81.0348, 33.9948],
            zoom: 16.2,
            pitch: 60,
            bearing: -30
        });


        // Add geolocate control but disable auto follow
        const geolocateControl = new mapboxgl.GeolocateControl({
            positionOptions: {
                enableHighAccuracy: true
            },
            trackUserLocation: false, // <--- IMPORTANT
            showUserHeading: true
        });
        map.addControl(new mapboxgl.NavigationControl(), 'bottom-right');
        map.addControl(geolocateControl, 'bottom-right');

        // When geolocate fires, manually fly to location
        map.on('load', () => {
            // Trigger once at load if desired
            // setTimeout(() => geolocateControl.trigger(), 500);
        });

        geolocateControl.on('geolocate', (position) => {
            const { latitude, longitude } = position.coords;
        
            // Ignore obviously bad locations (common from VPNs, bad signal, etc.)
            const isValidCoord = (
                typeof latitude === 'number' &&
                typeof longitude === 'number' &&
                latitude !== 0 &&
                longitude !== 0
            );
        
            if (!isValidCoord) {
                console.warn("🌍 Ignored invalid geolocation: ", latitude, longitude);
                Toastify({
                    text: "⚠️ Couldn't detect a valid location. Please try again.",
                    duration: 3000,
                    gravity: "bottom",
                    position: "right",
                    backgroundColor: "#ffc107",
                    close: true
                }).showToast();
                return;
            }
        
            map.flyTo({
                center: [longitude, latitude],
                zoom: 18,
                pitch: 60,
                bearing: -30,
                speed: 1.2,
                curve: 1.4
            });
        });
        
        const labelLayerId = map.getStyle().layers.find(
            l => l.type === 'symbol' && l.layout?.['text-field']
        )?.id;

        map.addLayer({
            id: 'add-3d-buildings',
            source: 'composite',
            'source-layer': 'building',
            filter: ['==', 'extrude', 'true'],
            type: 'fill-extrusion',
            minzoom: 15,
            paint: {
                'fill-extrusion-color': '#aaa',
                'fill-extrusion-height': [
                    "interpolate", ["linear"], ["zoom"],
                    15, 0,
                    15.05, ["get", "height"]
                ],
                'fill-extrusion-base': [
                    "interpolate", ["linear"], ["zoom"],
                    15, 0,
                    15.05, ["get", "min_height"]
                ],
                'fill-extrusion-opacity': 0.6
            }
        }, labelLayerId);
    });
}

// -------------------------
// Marker Interaction
// -------------------------

/**
 * Opens the popup associated with a marker.
 * Visually highlights the marker, centers the map on it,
 * and dispatches an event to highlight the event card.
 */
export function openPopupWithZoom(marker, eventData = null) {
    openPopups.forEach(p => p.remove());
    openPopups = [];

    Object.values(markers).forEach(({ marker }) => {
        marker.getElement().classList.remove('pulse');
        marker.getElement().style.zIndex = "";
    });

    const el = marker.getElement();
    el.classList.add('pulse');
    el.style.zIndex = 9999;

    const popup = marker.getPopup();
    popup.addTo(map);
    openPopups.push(popup);

    map.flyTo({
        center: marker.getLngLat(),
        zoom: 18,
        speed: 0.8,
        curve: 1.5
    });

    if (eventData) {
        document.dispatchEvent(new CustomEvent('highlightEventCard', {
            detail: { eventId: eventData.id }
        }));
    }
}

/**
 * Fades out the popup and visual highlight for a selected marker.
 * Used when deselecting or clearing event view state.
 */
export function fadeOutSelection(marker) {
    if (marker?.getPopup()) {
        const popupEl = document.querySelector('.mapboxgl-popup');
        if (popupEl) {
            popupEl.classList.add('fade-out');
            setTimeout(() => marker.getPopup().remove(), 300);
        } else {
            marker.getPopup().remove();
        }
    }

    if (marker?.getElement()) {
        const el = marker.getElement();
        setTimeout(() => {
            el.classList.remove('pulse');
            el.style.zIndex = "";
        }, 400);
    }

    const card = document.querySelector('.event-card.highlighted');
    if (card) {
        const badge = card.querySelector('.viewing-badge');
        if (badge) badge.classList.add('fade-out');
        setTimeout(() => {
            card.classList.remove('highlighted');
            if (badge) badge.remove();
        }, 400);
    }
}

// -------------------------
// Marker Rendering
// -------------------------

/**
 * Renders all event markers to the map.
 * Events at the same coordinates are offset in a circular pattern.
 * Automatically sets bounds unless preserveView is true.
 */
export function renderMapMarkers(eventList, { preserveView = false } = {}) {
    bounds = new mapboxgl.LngLatBounds();
    Object.values(markers).forEach(({ marker }) => marker.remove());
    markers = {};

    const coordinateCounts = {};
    const today = new Date();
    const todayLocal = new Date(today.getFullYear(), today.getMonth(), today.getDate());

    const futureEvents = eventList.filter(event => {
        const [year, month, day] = event.date.split('-').map(Number);
        return new Date(year, month - 1, day) >= todayLocal;
    });

    futureEvents.forEach(event => {
        const key = `${Number(event.longitude).toFixed(6)}_${Number(event.latitude).toFixed(6)}`;
        const baseOffset = 0.00025;     // Initial radius
        const angleStep = 45;           // Degrees between markers
        const radiusStep = 0.00025;     // Increase per full spiral

        if (!coordinateCounts[key]) {
            coordinateCounts[key] = 0;
        }

        const count = coordinateCounts[key]++;
        const loop = Math.floor(count / 8); // Every 8 markers = new ring
        const positionInLoop = count % 8;

        const angle = positionInLoop * angleStep * (Math.PI / 180);
        const radius = baseOffset + (loop * radiusStep);

        const offsetLon = Math.cos(angle) * radius;
        const offsetLat = Math.sin(angle) * radius;


        const markerLon = event.longitude + offsetLon;
        const markerLat = event.latitude + offsetLat;

        const saved = isSaved(event.id, window.SAVED_EVENT_IDS);
        const saveBtnHTML = `<button class="btn btn-sm save-event-btn ${saved ? 'btn-danger' : 'btn-success'}" data-id="${event.id}">${saved ? 'Unsave' : 'Save'}</button>`;

        const popupHTML = `
            <div class="popup-inner-side-layout">
                <div class="popup-content">
                <h4>${event.title}</h4>
                <p>${event.popup_description}</p>
                <p><strong>When:</strong> ${event.time}, ${event.date}</p>
                ${event.location ? `<p><strong>Where:</strong> ${event.location}</p>` : ''}
                ${event.admission_cost ? `<p><strong>Cost:</strong> ${event.admission_cost}</p>` : ''}
                ${event.link ? `<p><a href='${event.link}' target='_blank'>More Info</a></p>` : ''}
                ${window.innerWidth <= 768
                ? `
                        <div class="event-popup-buttons">
                        ${String(event.created_by) === window.CURRENT_USER_ID || window.USER_IS_ADMIN === "true"
                    ? `
                                <button class="btn btn-sm btn-warning edit-event" data-id="${event.id}">Edit</button>
                                <button class="btn btn-sm btn-danger delete-event" data-id="${event.id}">Delete</button>
                            `
                    : ''
                }
                        <button class="btn btn-sm ${saved ? 'btn-danger' : 'btn-success'} save-event-btn" data-id="${event.id}">
                            ${saved ? 'Unsave' : 'Save'}
                        </button>
                        </div>
                    `
                : saveBtnHTML
            }
                </div>
                ${event.image_url
                ? `<div class="popup-image-side"><img src="${event.image_url}" alt="Event image"></div>`
                : ''
            }
            </div>
            `;


        const popup = new mapboxgl.Popup({ offset: 40, anchor: 'top' }).setHTML(popupHTML);

        const el = document.createElement('div');
        el.className = 'mapboxgl-marker';
        el.style.backgroundImage = `url('${getMarkerImageForEvent(event)}')`;
        el.style.backgroundSize = "cover";
        el.style.width = "40px";
        el.style.height = "40px";
        el.style.borderRadius = "50%";
        el.style.cursor = "pointer";

        const marker = new mapboxgl.Marker({ element: el, anchor: 'center' })
            .setLngLat([markerLon, markerLat])
            .setPopup(popup)
            .addTo(map);

        marker.getElement().addEventListener('click', (e) => {
            e.stopPropagation();
            e.stopImmediatePropagation();
            openPopupWithZoom(marker, event);
        });

        markers[event.id] = { marker, event };
        bounds.extend(marker.getLngLat());

        if (window.CENTER_EVENT_ID && event.id == window.CENTER_EVENT_ID) {
            openPopupWithZoom(marker, event);
            window.CENTER_EVENT_ID = null;
        }
    });

    if (futureEvents.length > 0 && !preserveView) {
        if (!firstLoad) {
            map.fitBounds(bounds, { padding: 50 });
        } else {
            firstLoad = false;
        }
    }

    window.markers = markers;
}

// -------------------------
// Map Reset
// -------------------------

/**
 * Resets the map view to its default zoom, pitch, and bearing.
 * Called when clearing selection or toggling filters.
 */
export function resetToDefaultView() {
    if (!map) return;

    map.flyTo({
        zoom: 16.2,
        pitch: 60,
        speed: 0.7,
        curve: 1.4
    });
}