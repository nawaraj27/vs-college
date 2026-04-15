// Admission Search Functionality
function initAdmissionSearch() {
    const searchInput = document.querySelector('.admission-search-section .search-input');
    const searchButton = document.querySelector('.admission-search-section .btn-search');
    const admissionCards = document.querySelectorAll('.single_admission');
    
    if (!searchInput || !searchButton) return;
    
    // Search function
    function performSearch() {
        const searchTerm = searchInput.value.toLowerCase().trim();
        
        admissionCards.forEach(card => {
            const courseTitle = card.querySelector('h4 a').textContent.toLowerCase();
            const courseTag = card.querySelector('.tag').textContent.toLowerCase();
            const courseDescription = card.querySelector('p').textContent.toLowerCase();
            
            const matchesSearch = courseTitle.includes(searchTerm) || 
                                 courseTag.includes(searchTerm) || 
                                 courseDescription.includes(searchTerm);
            
            const parentCol = card.closest('.col-lg-4, .col-md-6');
            if (parentCol) {
                if (matchesSearch || searchTerm === '') {
                    parentCol.style.display = 'flex';
                    // Add fade-in animation
                    parentCol.style.animation = 'fadeIn 0.3s ease-in';
                } else {
                    parentCol.style.display = 'none';
                }
            }
        });
        
        // Show "no results" message if needed
        const visibleCards = Array.from(admissionCards).filter(card => {
            const parentCol = card.closest('.col-lg-4, .col-md-6');
            return parentCol && parentCol.style.display !== 'none';
        });
        
        let noResultsMessage = document.querySelector('.admission-no-results-message');
        if (visibleCards.length === 0 && searchTerm !== '') {
            if (!noResultsMessage) {
                noResultsMessage = document.createElement('div');
                noResultsMessage.className = 'admission-no-results-message text-center py-5';
                noResultsMessage.innerHTML = `
                    <div class="container">
                        <h4 class="text-muted">No admissions found matching "${searchTerm}"</h4>
                        <p class="text-muted">Try searching with different keywords</p>
                    </div>
                `;
                document.querySelector('.admission-grid').insertBefore(noResultsMessage, document.querySelector('.admission-grid').firstChild);
            }
        } else if (noResultsMessage) {
            noResultsMessage.remove();
        }
    }
    
    // Event listeners
    searchInput.addEventListener('input', performSearch);
    searchInput.addEventListener('keyup', (e) => {
        if (e.key === 'Enter') {
            performSearch();
        }
    });
    
    searchButton.addEventListener('click', performSearch);
    
    // Clear search on escape key
    document.addEventListener('keyup', (e) => {
        if (e.key === 'Escape') {
            searchInput.value = '';
            performSearch();
            searchInput.blur();
        }
    });
}

// Initialize search when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initAdmissionSearch();
});

// Event Search Functionality
function initEventSearch() {
    const searchInput = document.querySelector('.event-search-section .search-input');
    const searchButton = document.querySelector('.event-search-section .btn-search');
    const eventCards = document.querySelectorAll('.card');
    
    if (!searchInput || !searchButton) return;
    
    // Search function
    function performSearch() {
        const searchTerm = searchInput.value.toLowerCase().trim();
        
        eventCards.forEach(card => {
            const eventTitle = card.querySelector('h3').textContent.toLowerCase();
            const eventDescription = card.querySelector('p').textContent.toLowerCase();
            const eventTags = Array.from(card.querySelectorAll('.tag')).map(tag => tag.textContent.toLowerCase());
            
            const matchesSearch = eventTitle.includes(searchTerm) || 
                                 eventDescription.includes(searchTerm) ||
                                 eventTags.some(tag => tag.includes(searchTerm));
            
            const parentCol = card.closest('.card');
            if (parentCol) {
                if (matchesSearch || searchTerm === '') {
                    parentCol.style.display = 'block';
                    // Add fade-in animation
                    parentCol.style.animation = 'fadeIn 0.3s ease-in';
                } else {
                    parentCol.style.display = 'none';
                }
            }
        });
        
        // Show "no results" message if needed
        const visibleCards = Array.from(eventCards).filter(card => {
            const parentCol = card.closest('.card');
            return parentCol && parentCol.style.display !== 'none';
        });
        
        let noResultsMessage = document.querySelector('.event-no-results-message');
        if (visibleCards.length === 0 && searchTerm !== '') {
            if (!noResultsMessage) {
                noResultsMessage = document.createElement('div');
                noResultsMessage.className = 'event-no-results-message text-center py-5';
                noResultsMessage.innerHTML = `
                    <div class="container">
                        <h4 class="text-muted">No events found matching "${searchTerm}"</h4>
                        <p class="text-muted">Try searching with different keywords</p>
                    </div>
                `;
                document.querySelector('.events-container').insertBefore(noResultsMessage, document.querySelector('.events-container').firstChild);
            }
        } else if (noResultsMessage) {
            noResultsMessage.remove();
        }
    }
    
    // Event listeners
    searchInput.addEventListener('input', performSearch);
    searchInput.addEventListener('keyup', (e) => {
        if (e.key === 'Enter') {
            performSearch();
        }
    });
    
    searchButton.addEventListener('click', performSearch);
    
    // Clear search on escape key
    document.addEventListener('keyup', (e) => {
        if (e.key === 'Escape') {
            searchInput.value = '';
            performSearch();
            searchInput.blur();
        }
    });
}

// Initialize search when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initEventSearch();
});

// Course Search Functionality
function initCourseSearch() {
    const searchInput = document.querySelector('.search-input');
    const searchButton = document.querySelector('.btn-search');
    const courseCards = document.querySelectorAll('.single_course');
    
    if (!searchInput || !searchButton) return;
    
    // Search function
    function performSearch() {
        const searchTerm = searchInput.value.toLowerCase().trim();
        
        courseCards.forEach(card => {
            const courseTitle = card.querySelector('h4 a').textContent.toLowerCase();
            const courseTag = card.querySelector('.tag').textContent.toLowerCase();
            const courseDescription = card.querySelector('p').textContent.toLowerCase();
            
            const matchesSearch = courseTitle.includes(searchTerm) || 
                                 courseTag.includes(searchTerm) || 
                                 courseDescription.includes(searchTerm);
            
            const parentCol = card.closest('.col-lg-4, .col-md-6');
            if (parentCol) {
                if (matchesSearch || searchTerm === '') {
                    parentCol.style.display = 'flex';
                    // Add fade-in animation
                    parentCol.style.animation = 'fadeIn 0.3s ease-in';
                } else {
                    parentCol.style.display = 'none';
                }
            }
        });
        
        // Show "no results" message if needed
        const visibleCards = Array.from(courseCards).filter(card => {
            const parentCol = card.closest('.col-lg-4, .col-md-6');
            return parentCol && parentCol.style.display !== 'none';
        });
        
        let noResultsMessage = document.querySelector('.no-results-message');
        if (visibleCards.length === 0 && searchTerm !== '') {
            if (!noResultsMessage) {
                noResultsMessage = document.createElement('div');
                noResultsMessage.className = 'no-results-message text-center py-5';
                noResultsMessage.innerHTML = `
                    <div class="container">
                        <h4 class="text-muted">No courses found matching "${searchTerm}"</h4>
                        <p class="text-muted">Try searching with different keywords</p>
                    </div>
                `;
                document.querySelector('.courses-grid').insertBefore(noResultsMessage, document.querySelector('.courses-grid').firstChild);
            }
        } else if (noResultsMessage) {
            noResultsMessage.remove();
        }
    }
    
    // Event listeners
    searchInput.addEventListener('input', performSearch);
    searchInput.addEventListener('keyup', (e) => {
        if (e.key === 'Enter') {
            performSearch();
        }
    });
    
    searchButton.addEventListener('click', performSearch);
    
    // Clear search on escape key
    document.addEventListener('keyup', (e) => {
        if (e.key === 'Escape') {
            searchInput.value = '';
            performSearch();
            searchInput.blur();
        }
    });
}

// Add fade-in animation
const style = document.createElement('style');
style.textContent = `
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
`;
document.head.appendChild(style);

// Initialize search when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initCourseSearch();
});

(function($) {
  "use strict";

  var nav_offset_top = $("header").height() + 50;
  /*-------------------------------------------------------------------------------
	  Navbar 
	-------------------------------------------------------------------------------*/

  //* Navbar Fixed
  function navbarFixed() {
    if ($(".header_area").length) {
      $(window).scroll(function() {
        var scroll = $(window).scrollTop();
        if (scroll >= nav_offset_top) {
          $(".header_area").addClass("navbar_fixed");
        } else {
          $(".header_area").removeClass("navbar_fixed");
        }
      });
    }
  }
  navbarFixed();

  // Search Toggle
  $("#search_input_box").hide();
  $("#search").on("click", function() {
    $("#search_input_box").slideToggle("slow");
    $("#search_input").focus();
  });
  $("#close_search").on("click", function() {
    $("#search_input_box").slideUp("slow");
  });

  /*----------------------------------------------------*/
  /*  Course Slider
    /*----------------------------------------------------*/
  function active_course() {
    if ($(".active_course").length) {
      $(".active_course").owlCarousel({
        loop: true,
        margin: 20,
        items: 3,
        nav: true,
        autoplay: 2500,
        smartSpeed: 1500,
        dots: false,
        responsiveClass: true,
        thumbs: true,
        thumbsPrerendered: true,
        navText: [
          "<img src='" + (typeof window.STATIC_URL !== "undefined" ? window.STATIC_URL : "") + "img/prev.png' alt=''>",
          "<img src='" + (typeof window.STATIC_URL !== "undefined" ? window.STATIC_URL : "") + "img/next.png' alt=''>"
        ],
        responsive: {
          0: {
            items: 1,
            margin: 0
          },
          991: {
            items: 2,
            margin: 30
          },
          1200: {
            items: 3,
            margin: 30
          }
        }
      });
    }
  }
  active_course();

  /*----------------------------------------------------*/
  /*  Event Slider
    /*----------------------------------------------------*/
  function active_event() {
    if ($(".active_event").length) {
      $(".active_event").owlCarousel({
        loop: true,
        margin: 30,
        items: 2,
        nav: false,
        autoplay: 2500,
        smartSpeed: 1500,
        dots: false,
        responsiveClass: true,
        thumbs: true,
        thumbsPrerendered: true
      });
    }
  }
  active_event();

  /*----------------------------------------------------*/
  /*  Testimonials Slider
    /*----------------------------------------------------*/
  function testimonials_slider() {
    if ($(".testi_slider").length) {
      $(".testi_slider").owlCarousel({
        loop: true,
        margin: 30,
        items: 2,
        autoplay: 2500,
        smartSpeed: 2500,
        dots: true,
        responsiveClass: true,
        responsive: {
          0: {
            items: 1
          },
          991: {
            items: 2
          }
        }
      });
    }
  }
  testimonials_slider();

  /*----------------------------------------------------*/
  /*  Partners Slider
    /*----------------------------------------------------*/
  function partners_slider() {
    console.log("Initializing partners slider...");
    if ($(".partners_slider").length) {
      console.log("Partners slider element found");
      $(".partners_slider").owlCarousel({
        loop: true,
        margin: 30,
        items: 5,
        nav: false,
        autoplay: true,
        smartSpeed: 1500,
        dots: false,
        responsiveClass: true,
        responsive: {
          0: {
            items: 2,
            margin: 20
          },
          600: {
            items: 3,
            margin: 25
          },
          1000: {
            items: 5,
            margin: 30
          }
        }
      });
      console.log("Partners slider initialized");
    } else {
      console.log("Partners slider element not found");
    }
  }
  
  // Initialize on document ready
  $(document).ready(function() {
    partners_slider();
    events_slider();
  });

  /*----------------------------------------------------*/
  /*  Events Slider
    /*----------------------------------------------------*/
  function events_slider() {
    console.log("Initializing events slider...");
    if ($(".active_events").length) {
      console.log("Events slider element found");
      $(".active_events").owlCarousel({
        loop: true,
        margin: 30,
        items: 3,
        nav: false,
        autoplay: true,
        smartSpeed: 1500,
        dots: false,
        responsiveClass: true,
        responsive: {
          0: {
            items: 1,
            margin: 20
          },
          600: {
            items: 2,
            margin: 25
          },
          1000: {
            items: 3,
            margin: 30
          }
        }
      });
      console.log("Events slider initialized");
    } else {
      console.log("Events slider element not found");
    }
  }

  /*----------------------------------------------------*/
  /*  MailChimp Slider
    /*----------------------------------------------------*/
  function mailChimp() {
    $("#mc_embed_signup")
      .find("form")
      .ajaxChimp();
  }
  mailChimp();

  $("select").niceSelect();

  /*----------------------------------------------------*/
  /*  Google map js
    /*----------------------------------------------------*/

  if ($("#mapBox").length) {
    var $lat = $("#mapBox").data("lat");
    var $lon = $("#mapBox").data("lon");
    var $zoom = $("#mapBox").data("zoom");
    var $marker = $("#mapBox").data("marker");
    var $info = $("#mapBox").data("info");
    var $markerLat = $("#mapBox").data("mlat");
    var $markerLon = $("#mapBox").data("mlon");
    var map = new GMaps({
      el: "#mapBox",
      lat: $lat,
      lng: $lon,
      scrollwheel: false,
      scaleControl: true,
      streetViewControl: false,
      panControl: true,
      disableDoubleClickZoom: true,
      mapTypeControl: false,
      zoom: $zoom,
      styles: [
        {
          featureType: "water",
          elementType: "geometry.fill",
          stylers: [
            {
              color: "#dcdfe6"
            }
          ]
        },
        {
          featureType: "transit",
          stylers: [
            {
              color: "#808080"
            },
            {
              visibility: "off"
            }
          ]
        },
        {
          featureType: "road.highway",
          elementType: "geometry.stroke",
          stylers: [
            {
              visibility: "on"
            },
            {
              color: "#dcdfe6"
            }
          ]
        },
        {
          featureType: "road.highway",
          elementType: "geometry.fill",
          stylers: [
            {
              color: "#ffffff"
            }
          ]
        },
        {
          featureType: "road.local",
          elementType: "geometry.fill",
          stylers: [
            {
              visibility: "on"
            },
            {
              color: "#ffffff"
            },
            {
              weight: 1.8
            }
          ]
        },
        {
          featureType: "road.local",
          elementType: "geometry.stroke",
          stylers: [
            {
              color: "#d7d7d7"
            }
          ]
        },
        {
          featureType: "poi",
          elementType: "geometry.fill",
          stylers: [
            {
              visibility: "on"
            },
            {
              color: "#ebebeb"
            }
          ]
        },
        {
          featureType: "administrative",
          elementType: "geometry",
          stylers: [
            {
              color: "#a7a7a7"
            }
          ]
        },
        {
          featureType: "road.arterial",
          elementType: "geometry.fill",
          stylers: [
            {
              color: "#ffffff"
            }
          ]
        },
        {
          featureType: "road.arterial",
          elementType: "geometry.fill",
          stylers: [
            {
              color: "#ffffff"
            }
          ]
        },
        {
          featureType: "landscape",
          elementType: "geometry.fill",
          stylers: [
            {
              visibility: "on"
            },
            {
              color: "#efefef"
            }
          ]
        },
        {
          featureType: "road",
          elementType: "labels.text.fill",
          stylers: [
            {
              color: "#696969"
            }
          ]
        },
        {
          featureType: "administrative",
          elementType: "labels.text.fill",
          stylers: [
            {
              visibility: "on"
            },
            {
              color: "#737373"
            }
          ]
        },
        {
          featureType: "poi",
          elementType: "labels.icon",
          stylers: [
            {
              visibility: "off"
            }
          ]
        },
        {
          featureType: "poi",
          elementType: "labels",
          stylers: [
            {
              visibility: "off"
            }
          ]
        },
        {
          featureType: "road.arterial",
          elementType: "geometry.stroke",
          stylers: [
            {
              color: "#d6d6d6"
            }
          ]
        },
        {
          featureType: "road",
          elementType: "labels.icon",
          stylers: [
            {
              visibility: "off"
            }
          ]
        },
        {},
        {
          featureType: "poi",
          elementType: "geometry.fill",
          stylers: [
            {
              color: "#dadada"
            }
          ]
        }
      ]
    });
  }
})(jQuery);
