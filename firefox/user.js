// =====================================================================
// Kitsune — préférences Firefox communes à tous les profils d'enquête
// Ce fichier est recopié dans chaque profil à chaque `enquete ouvrir`.
// Les réglages propres à l'enquête sont ajoutés à la fin automatiquement.
// =====================================================================

// --- Démarrage, interface
user_pref("browser.shell.checkDefaultBrowser", false);
user_pref("browser.aboutwelcome.enabled", false);
user_pref("browser.newtabpage.enabled", false);
user_pref("browser.newtabpage.activity-stream.showSponsored", false);
user_pref("browser.newtabpage.activity-stream.showSponsoredTopSites", false);
user_pref("browser.newtabpage.activity-stream.feeds.section.topstories", false);
user_pref("toolkit.legacyUserProfileCustomizations.stylesheets", true); // bandeau d'enquête
user_pref("privacy.userContext.enabled", true);                          // conteneurs
user_pref("privacy.userContext.ui.enabled", true);

// --- Télémétrie, études, rapports
user_pref("datareporting.healthreport.uploadEnabled", false);
user_pref("datareporting.policy.dataSubmissionEnabled", false);
user_pref("toolkit.telemetry.enabled", false);
user_pref("toolkit.telemetry.unified", false);
user_pref("toolkit.telemetry.archive.enabled", false);
user_pref("app.shield.optoutstudies.enabled", false);
user_pref("app.normandy.enabled", false);
user_pref("breakpad.reportURL", "");
user_pref("browser.tabs.crashReporting.sendReport", false);
user_pref("extensions.pocket.enabled", false);
user_pref("browser.discovery.enabled", false);

// --- Barre d'adresse et recherche : rien ne part sans action explicite
user_pref("browser.search.suggest.enabled", false);
user_pref("browser.urlbar.suggest.searches", false);
user_pref("browser.urlbar.speculativeConnect.enabled", false);
user_pref("browser.urlbar.quicksuggest.enabled", false);
user_pref("browser.fixup.alternate.enabled", false);
user_pref("keyword.enabled", true);

// --- Préchargements (fuites vers des sites non visités)
user_pref("network.prefetch-next", false);
user_pref("network.dns.disablePrefetch", true);
user_pref("network.dns.disablePrefetchFromHTTPS", true);
user_pref("network.predictor.enabled", false);
user_pref("network.http.speculative-parallel-limit", 0);
user_pref("browser.places.speculativeConnect.enabled", false);
user_pref("browser.send_pings", false);
user_pref("beacon.enabled", false);

// --- Réseau : DNS via le VPN (pas de DoH qui contournerait le tunnel), pas d'IPv6
user_pref("network.trr.mode", 5);
user_pref("network.dns.disableIPv6", true);
user_pref("network.proxy.socks_remote_dns", true);
user_pref("network.file.disable_unc_paths", true);
user_pref("network.gio.supported-protocols", "");
user_pref("dom.security.https_only_mode", true);

// --- WebRTC : principale source de fuite d'IP réelle
user_pref("media.peerconnection.enabled", false);
user_pref("media.peerconnection.ice.default_address_only", true);
user_pref("media.peerconnection.ice.no_host", true);
user_pref("media.navigator.enabled", false);

// --- Géolocalisation, capteurs, notifications
user_pref("geo.enabled", false);
user_pref("geo.provider.network.url", "");
user_pref("permissions.default.geo", 2);
user_pref("permissions.default.camera", 2);
user_pref("permissions.default.microphone", 2);
user_pref("permissions.default.desktop-notification", 2);
user_pref("dom.battery.enabled", false);

// --- Cookies et pistage : isolation par site (dFPI) + protection stricte
user_pref("network.cookie.cookieBehavior", 5);
user_pref("browser.contentblocking.category", "strict");
user_pref("privacy.trackingprotection.enabled", true);
user_pref("privacy.trackingprotection.socialtracking.enabled", true);
user_pref("privacy.partition.network_state", true);
user_pref("network.http.referer.XOriginTrimmingPolicy", 2);
user_pref("privacy.globalprivacycontrol.enabled", true);

// --- Mots de passe et formulaires : KeePassXC, pas le navigateur
user_pref("signon.rememberSignons", false);
user_pref("signon.autofillForms", false);
user_pref("browser.formfill.enable", false);
user_pref("extensions.formautofill.addresses.enabled", false);
user_pref("extensions.formautofill.creditCards.enabled", false);

// --- Historique CONSERVÉ volontairement : il fait partie de la traçabilité
//     de l'enquête. Les sessions de la persona restent connectées dans CE profil
//     uniquement (c'est le cloisonnement par profil qui protège).
user_pref("privacy.sanitize.sanitizeOnShutdown", false);
user_pref("places.history.enabled", true);

// --- Divers
user_pref("browser.safebrowsing.downloads.remote.enabled", false);
user_pref("dom.disable_window_move_resize", true);
user_pref("browser.download.manager.addToRecentDocs", false);
user_pref("browser.download.always_ask_before_handling_new_types", true);
user_pref("pdfjs.enableScripting", false);
user_pref("media.autoplay.default", 5);
