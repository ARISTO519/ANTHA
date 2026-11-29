const API_BASE = (localStorage.getItem("antha_api_base_v1") || "http://127.0.0.1:8000").replace(/\/+$/, "");
const UTILISATEUR_ID = 1;
const ADMIN_EMAILS = ["aristotesindulukoki02@gmail.com"];
const AUTH_SESSION_KEY = "antha_session_v1";
const PERMISSIONS_STORAGE_KEY = "antha_permissions_v1";
const SON_STORAGE_KEY = "antha_son_coupe_v1";
const CONVERSATIONS_STORAGE_PREFIX = "antha_conversations_u_";
const ACTIVE_CONV_STORAGE_PREFIX = "antha_active_conv_u_";
const CONTEXT_STORAGE_PREFIX = "antha_contexte_actif_u_";
const LANGUE_STORAGE_PREFIX = "antha_langue_u_";
const SIGNALEMENTS_STORAGE_KEY = "antha_signalements_admin_v1";
const MAX_CONVERSATIONS = 200;
const MAX_MESSAGES_PAR_CONV = 200;
const MAX_CONTEXT_MESSAGES = 6;
const OLLAMA_FETCH_TIMEOUT_MS = 65000;

const LANGUES_ANTHA = {
  auto: {
    code: "auto",
    label: "Auto",
    recognitionLang: "fr-FR",
    speechLang: "fr-FR",
    directive: ""
  },
  fr: {
    code: "fr",
    label: "Français",
    recognitionLang: "fr-FR",
    speechLang: "fr-FR",
    directive: "[Langue : Français — langue officielle de la RDC, administration, enseignement et institutions]"
  },
  ln: {
    code: "ln",
    label: "Lingala",
    recognitionLang: "fr-FR",
    speechLang: "fr-FR",
    directive: "[Langue : Lingala — langue de communication quotidienne à Kinshasa ; réponds en lingala naturel et clair]"
  },
  kg: {
    code: "kg",
    label: "Kikongo ya leta",
    recognitionLang: "fr-FR",
    speechLang: "fr-FR",
    directive: "[Langue : Kikongo ya leta — réponds en kikongo ya leta clair et naturel]"
  },
  sw: {
    code: "sw",
    label: "Swahili",
    recognitionLang: "sw-KE",
    speechLang: "sw-KE",
    directive: "[Langue : Swahili — réponds en swahili clair et naturel]"
  },
  lua: {
    code: "lua",
    label: "Tshiluba",
    recognitionLang: "fr-FR",
    speechLang: "fr-FR",
    directive: "[Langue : Tshiluba — réponds en tshiluba clair et naturel]"
  },
  en: {
    code: "en",
    label: "Anglais",
    recognitionLang: "en-US",
    speechLang: "en-US",
    directive: "[Langue : Anglais — respond clearly in English]"
  }
};

const SALUTATIONS_PAR_LANGUE = {
  auto: (nom) => `Bonjour ${nom}, que voulez-vous discuter aujourd'hui ?`,
  fr: (nom) => `Bonjour ${nom}, que voulez-vous discuter aujourd'hui ?`,
  ln: (nom) => `Mbote ${nom}, olingi tosolola nini lelo ?`,
  kg: (nom) => `Mbote ${nom}, nki nge zola kutubila bubu yayi ?`,
  sw: (nom) => `Habari ${nom}, ungependa tuzungumze nini leo ?`,
  lua: (nom) => `Muoyo ${nom}, udi musue tuyikile tshinyi lelu ?`,
  en: (nom) => `Hello ${nom}, what would you like to talk about today?`
};

const UI_TEXTES_PAR_LANGUE = {
  fr: {
    placeholderChat: "Demande à ANTHA...",
    envoyer: "Envoyer",
    deconnexion: "Déconnexion",
    connecte: "Connecté",
    horsLigne: "Hors ligne",
    audioActif: "Lecture vocale : active",
    audioCoupe: "Lecture vocale : coupée",
    navAgent: "Agent",
    navDiscussions: "Discussions",
    navUnivers: "Univers",
    navAdmin: "Admin",
    reflechit: "ANTHA réfléchit..."
  },
  ln: {
    placeholderChat: "Tuna ANTHA...",
    envoyer: "Tinda",
    deconnexion: "Kobima",
    connecte: "Na interneti",
    horsLigne: "Zanga interneti",
    audioActif: "Kotanga na mongongo : ezali",
    audioCoupe: "Kotanga na mongongo : ekangami",
    navAgent: "Agent",
    navDiscussions: "Masolo",
    navUnivers: "Mokili",
    navAdmin: "Admin",
    reflechit: "ANTHA azali kokanisa..."
  },
  kg: {
    placeholderChat: "Yula ANTHA...",
    envoyer: "Tinda",
    deconnexion: "Basika",
    connecte: "Na interneti",
    horsLigne: "Kondwa interneti",
    audioActif: "Kutanga na ndinga : kele",
    audioCoupe: "Kutanga na ndinga : me kanga",
    navAgent: "Agent",
    navDiscussions: "Masolo",
    navUnivers: "Nsi",
    navAdmin: "Admin",
    reflechit: "ANTHA ke yindula..."
  },
  sw: {
    placeholderChat: "Muulize ANTHA...",
    envoyer: "Tuma",
    deconnexion: "Ondoka",
    connecte: "Mtandaoni",
    horsLigne: "Nje ya mtandao",
    audioActif: "Usomaji kwa sauti : unafanya kazi",
    audioCoupe: "Usomaji kwa sauti : umezimwa",
    navAgent: "Agent",
    navDiscussions: "Mazungumzo",
    navUnivers: "Ulimwengu",
    navAdmin: "Admin",
    reflechit: "ANTHA anafikiri..."
  },
  lua: {
    placeholderChat: "Ebeja ANTHA...",
    envoyer: "Tuma",
    deconnexion: "Patuka",
    connecte: "Ku enternete",
    horsLigne: "Kapayi enternete",
    audioActif: "Kubala ne dîyi : kudi",
    audioCoupe: "Kubala ne dîyi : mukuangata",
    navAgent: "Agent",
    navDiscussions: "Miyuki",
    navUnivers: "Buloba",
    navAdmin: "Admin",
    reflechit: "ANTHA udi wela meji..."
  },
  en: {
    placeholderChat: "Ask ANTHA...",
    envoyer: "Send",
    deconnexion: "Log out",
    connecte: "Online",
    horsLigne: "Offline",
    audioActif: "Voice reading: active",
    audioCoupe: "Voice reading: muted",
    navAgent: "Agent",
    navDiscussions: "Chats",
    navUnivers: "Universe",
    navAdmin: "Admin",
    reflechit: "ANTHA is thinking..."
  }
};
UI_TEXTES_PAR_LANGUE.auto = UI_TEXTES_PAR_LANGUE.fr;

const CONTEXTES_UNIVERS = {
  entrepreneuriat: {
    label: "Entrepreneuriat",
    prefixe: "[Univers : Entrepreneuriat — Création d'activité, vente, gestion financière et clientèle]",
    actions: {
      parcours: "Donne-moi un parcours d'apprentissage structuré en 5 étapes pour débuter dans l'entrepreneuriat avec un petit capital.",
      plan: "Aide-moi à structurer un plan d'action concret pour lancer et développer une activité rentable."
    }
  },
  langues: {
    label: "Cours de langues",
    prefixe: "[Univers : Cours de langues — Pratique orale, vocabulaire et expression naturelle]",
    actions: {
      lecon: "Propose-moi une leçon courte et pratique avec vocabulaire utile, exemples et petit exercice.",
      dialogue: "Lance un exercice de dialogue guidé pour pratiquer la conversation du quotidien."
    }
  },
  metiers: {
    label: "Apprendre un métier",
    prefixe: "[Univers : Apprendre un métier — Étapes pratiques, outils, compétences et sécurité]",
    actions: {
      bases: "Présente-moi les métiers les plus demandés et comment bien démarrer l'apprentissage d'un métier concret."
    }
  },
  psychologie: {
    label: "Soutien psy & Bien-être",
    prefixe: "[Univers : Soutien psy & Bien-être — Écoute, gestion du stress et clarté mentale. Rappel : soutien éducatif et d'écoute, sans poser de diagnostic médical ou clinique.]",
    actions: {
      apaisement: "Guide-moi étape par étape dans un exercice simple pour calmer le stress et retrouver mon calme.",
      clarte: "Aide-moi à mettre de l'ordre dans mes pensées et à identifier ce qui pèse le plus en ce moment."
    }
  },
  sante: {
    label: "Santé & Prévention",
    prefixe: "[Univers : Santé & Prévention — Hygiène de vie, prévention et repères généraux. Rappel : information éducative générale uniquement, ne remplace pas un médecin.]",
    actions: {
      prevention: "Donne-moi des repères clairs de prévention et d'hygiène quotidienne pour protéger ma santé.",
      habitudes: "Aide-moi à mettre en place de bonnes habitudes de sommeil, d'hydratation et d'énergie au quotidien."
    }
  },
  travail_ecole: {
    label: "École, Travail & Affaires",
    prefixe: "[Univers : École, Travail & Affaires — Études, productivité, rapports et suivi opérationnel]",
    actions: {
      fiche: "Prépare une fiche claire et structurée (résumé, points essentiels, exemple concret et prochaine étape).",
      organisation: "Aide-moi à organiser mes priorités, mon planning et le suivi de mes dossiers."
    }
  }
};

const VARIANTES_WAKE_DIRECTES = [
  "antha",
  "anta",
  "enta",
  "ansa",
  "ança",
  "andha",
  "hantha",
  "anda",
  "inta",
  "inter",
  "ata",
  "on t'a",
  "on ta",
  "en temps"
];

const VARIANTES_WAKE_AMBIGUES = [
  "hunter",
  "honda"
];

const CATALOGUE_PERMISSIONS = [
  {
    id: "microphone",
    titre: "Microphone & Écoute vocale",
    description: "Écoute tes commandes vocales et la détection du mot d'activation « ANTHA ».",
    defaut: true
  },
  {
    id: "accessibilite",
    titre: "Mode Accessibilité & Lecture vocale",
    description: "Lit à voix haute uniquement les actions et tâches liées aux accès autorisés.",
    defaut: true
  },
  {
    id: "fichiers",
    titre: "Fichiers & Espace de travail",
    description: "Crée, copie ou organise des dossiers et documents autorisés.",
    defaut: true
  },
  {
    id: "windows_apps",
    titre: "Contrôle Windows & Applications",
    description: "Ouvre des applications (Word, Excel, navigateur) et exécute des tâches.",
    defaut: true
  },
  {
    id: "contacts_appels_messages",
    titre: "Contacts, Appels & Messages",
    description: "Prépare appels ou messages avec confirmation obligatoire avant envoi.",
    defaut: false
  },
  {
    id: "ecran_media",
    titre: "Écran, Navigation & Multimédia",
    description: "Aide à naviguer sur l'interface et contrôle la lecture multimédia.",
    defaut: false
  }
];

let modeActuel = "connecte";
let automatisationActive = false;
let recognition = null;
let isListening = false;
let wakeWatchEnabled = false;
let wakeRecognition = null;
let wakeRestartTimer = null;
let sessionUtilisateur = chargerSessionUtilisateur();
let conversationActiveId = chargerConversationActiveId();
let contexteUniversActif = chargerContexteUnivers();
let langueAntha = chargerLangueAntha();
let sonCoupeManuel = chargerEtatSonCoupe();
let permissionsActuelles = chargerPermissionsDepuisStockage();
let derniereAlerteMicro = "";
let voixAccueilJouee = false;
let isSpeaking = false;
let requeteRechercheMemoire = "";
let comptesAdminCache = [];
let signalementsAdminCache = chargerSignalementsLocaux();
let rvStream = null;
let indicateurReflexionEl = null;

function echapperHtml(texte) {
  return String(texte ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function echapperRegex(texte) {
  return String(texte).replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

function compilerMotif(liste) {
  return liste
    .map(v => echapperRegex(v).replace(/['’]/g, "['’]?"))
    .join("|");
}

function formaterDateCourte() {
  try {
    return new Date().toLocaleString("fr-FR", {
      day: "2-digit",
      month: "2-digit",
      hour: "2-digit",
      minute: "2-digit"
    });
  } catch (e) {
    return "";
  }
}

async function fetchAvecTimeout(url, options = {}, timeoutMs = 4000) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    return await fetch(url, { ...options, signal: controller.signal });
  } finally {
    clearTimeout(timer);
  }
}

function estEmailAdmin(email) {
  const propre = String(email || "").trim().toLowerCase();
  return Boolean(propre && ADMIN_EMAILS.includes(propre));
}

function normaliserSessionUtilisateur(user) {
  if (!user || typeof user !== "object") return null;
  const emailPropre = String(user.email || "").trim().toLowerCase();
  const roleCalcule = user.role === "admin" || estEmailAdmin(emailPropre) ? "admin" : (user.role || "utilisateur");
  return {
    ...user,
    id: user.id ? Number(user.id) : UTILISATEUR_ID,
    email: emailPropre,
    role: roleCalcule
  };
}

function extraireUtilisateurReponse(data) {
  if (!data || typeof data !== "object") return null;
  if (data.utilisateur && typeof data.utilisateur === "object") return data.utilisateur;
  if (data.user && typeof data.user === "object") return data.user;
  if (data.data && data.data.utilisateur) return data.data.utilisateur;
  if (data.id || data.email) return data;
  return null;
}

function extraireMessageErreurAuth(data, fallback = "Connexion impossible.") {
  if (!data) return fallback;
  if (typeof data.detail === "string") return data.detail;
  if (data.detail && typeof data.detail === "object") {
    return data.detail.erreur || data.detail.message || JSON.stringify(data.detail);
  }
  return data.erreur || data.message || fallback;
}

function chargerSessionUtilisateur() {
  try {
    const brut = localStorage.getItem(AUTH_SESSION_KEY);
    return brut ? normaliserSessionUtilisateur(JSON.parse(brut)) : null;
  } catch (e) {
    return null;
  }
}

function sauvegarderSessionUtilisateur(user) {
  sessionUtilisateur = user ? normaliserSessionUtilisateur(user) : null;
  try {
    if (sessionUtilisateur) {
      localStorage.setItem(AUTH_SESSION_KEY, JSON.stringify(sessionUtilisateur));
    } else {
      localStorage.removeItem(AUTH_SESSION_KEY);
    }
  } catch (e) {}
}

function obtenirUtilisateurCourantId() {
  return sessionUtilisateur && sessionUtilisateur.id ? Number(sessionUtilisateur.id) : UTILISATEUR_ID;
}

function obtenirNomUtilisateur(user = sessionUtilisateur) {
  if (!user) return "ami";
  const brut = String(user.nom_complet || user.nom || "").trim();
  if (brut) {
    return brut.split(/\s+/)[0];
  }
  const email = String(user.email || "").trim();
  if (email.includes("@")) {
    const prefixe = email.split("@")[0].replace(/[._-]+/g, " ").trim();
    if (prefixe) {
      const premierMot = prefixe.split(/\s+/)[0];
      return premierMot.charAt(0).toUpperCase() + premierMot.slice(1);
    }
  }
  return "ami";
}

function construireAccueilPersonnalise(user = sessionUtilisateur, codeLangue = langueAntha) {
  const nom = obtenirNomUtilisateur(user);
  const generateur = SALUTATIONS_PAR_LANGUE[codeLangue] || SALUTATIONS_PAR_LANGUE.fr;
  return generateur(nom);
}

function initialiserBulleAccueilChat(user = sessionUtilisateur) {
  const chat = document.getElementById("chatArea");
  if (!chat) return;
  const msgsExistants = chat.querySelectorAll(".msg").length;
  const accueil = construireAccueilPersonnalise(user);
  const texteActuel = (chat.textContent || "").trim();
  if (msgsExistants === 0 || texteActuel === "Bonjour, je suis ANTHA, votre agent IA.") {
    chat.innerHTML = `<div class="msg antha">${echapperHtml(accueil)}</div>`;
  }
}

function estUtilisateurAdmin() {
  if (!sessionUtilisateur) return false;
  return sessionUtilisateur.role === "admin" || estEmailAdmin(sessionUtilisateur.email);
}

function cleConversationsUtilisateur(userId = obtenirUtilisateurCourantId()) {
  return `${CONVERSATIONS_STORAGE_PREFIX}${Number(userId) || UTILISATEUR_ID}`;
}

function cleConvActiveUtilisateur(userId = obtenirUtilisateurCourantId()) {
  return `${ACTIVE_CONV_STORAGE_PREFIX}${Number(userId) || UTILISATEUR_ID}`;
}

function cleContexteUtilisateur(userId = obtenirUtilisateurCourantId()) {
  return `${CONTEXT_STORAGE_PREFIX}${Number(userId) || UTILISATEUR_ID}`;
}

function cleLangueUtilisateur(userId = obtenirUtilisateurCourantId()) {
  const cleEspace = estUtilisateurAdmin() ? "admin" : `u_${Number(userId) || UTILISATEUR_ID}`;
  return `${LANGUE_STORAGE_PREFIX}${cleEspace}`;
}

function rechargerEtatUtilisateurActif() {
  conversationActiveId = chargerConversationActiveId();
  contexteUniversActif = chargerContexteUnivers();
  langueAntha = chargerLangueAntha();
  requeteRechercheMemoire = "";
  majUILangueAntha();
  appliquerLangueInterface(langueAntha);
  majUIContexteUnivers();
  afficherListeConversations();
}

function afficherFeedbackAuth(message, type = "error") {
  const box = document.getElementById("authFeedback");
  if (!box) return;
  box.className = `neu-feedback ${type}`;
  box.textContent = message;
}

function effacerFeedbackAuth() {
  const box = document.getElementById("authFeedback");
  if (!box) return;
  box.className = "neu-feedback";
  box.textContent = "";
}

function basculerVisibiliteMotDePasse(inputId, btnEl) {
  const input = document.getElementById(inputId);
  if (!input) return;

  const estMasque = input.type === "password";
  input.type = estMasque ? "text" : "password";

  if (btnEl) {
    btnEl.setAttribute("aria-label", estMasque ? "Masquer le mot de passe" : "Afficher le mot de passe");
    btnEl.innerHTML = estMasque
      ? `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94"/><path d="M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19"/><path d="M14.12 14.12a3 3 0 1 1-4.24-4.24"/><line x1="1" y1="1" x2="23" y2="23"/></svg>`
      : `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>`;
  }
}

function basculerVueAuth(vue) {
  effacerFeedbackAuth();
  const loginEl = document.getElementById("authLoginView");
  const signupEl = document.getElementById("authSignupView");
  const forgotEl = document.getElementById("authForgotView");
  const step2El = document.getElementById("forgotStep2Form");

  if (loginEl) loginEl.style.display = vue === "login" ? "block" : "none";
  if (signupEl) signupEl.style.display = vue === "signup" ? "block" : "none";
  if (forgotEl) forgotEl.style.display = vue === "forgot" ? "block" : "none";
  if (vue === "forgot" && step2El) step2El.style.display = "none";
}

function appliquerEtatConnexionUI() {
  const authScreen = document.getElementById("authScreen");
  const appShell = document.getElementById("appShell");
  const navAdmin = document.getElementById("nav-admin");
  const logoutBtn = document.getElementById("logoutBtn");
  const splash = document.getElementById("antha-splash");

  if (splash && !splash.classList.contains("splash-hidden")) {
    splash.classList.add("splash-hidden");
  }

  const estConnecte = Boolean(sessionUtilisateur && (sessionUtilisateur.id || sessionUtilisateur.email));
  const estAdmin = estUtilisateurAdmin();

  if (authScreen) {
    authScreen.style.display = estConnecte ? "none" : "flex";
  }
  if (appShell) {
    appShell.style.display = estConnecte ? "flex" : "none";
  }
  if (navAdmin) {
    navAdmin.style.display = estAdmin ? "flex" : "none";
  }
  if (logoutBtn) {
    logoutBtn.style.display = estConnecte ? "inline-flex" : "none";
  }

  if (estConnecte && !estAdmin) {
    const viewAdmin = document.getElementById("view-admin");
    if (viewAdmin && viewAdmin.classList.contains("active")) {
      switchView("chat");
    }
  }
}

function ouvrirApplicationFluide(user, messageAccueil = null) {
  const userNorm = normaliserSessionUtilisateur({
    id: user?.id ?? UTILISATEUR_ID,
    email: user?.email || "",
    nom_complet: user?.nom_complet || user?.nom || "",
    role: user?.role || "utilisateur"
  });

  sauvegarderSessionUtilisateur(userNorm);
  rechargerEtatUtilisateurActif();
  effacerFeedbackAuth();
  appliquerEtatConnexionUI();
  switchView("chat");

  const accueilFinal = messageAccueil || construireAccueilPersonnalise(userNorm, langueAntha);
  const chat = document.getElementById("chatArea");
  if (chat) {
    chat.innerHTML = `<div class="msg antha">${echapperHtml(accueilFinal)}</div>`;
  }

  setTimeout(() => {
    document.getElementById("msgInput")?.focus();
  }, 80);

  verifierSanteEtProfil().catch(() => {});
  if (estUtilisateurAdmin()) {
    chargerDashboardAdmin().catch(() => {});
  }
}

async function connexionDirecteParMail() {
  effacerFeedbackAuth();
  const emailInput = document.getElementById("loginEmail");
  const email = (emailInput?.value || "").trim().toLowerCase();

  if (!email || !email.includes("@")) {
    afficherFeedbackAuth("Saisissez d'abord votre adresse email pour continuer directement.", "error");
    emailInput?.focus();
    return;
  }

  try {
    const res = await fetchAvecTimeout(`${API_BASE}/api/auth/connexion-directe`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email })
    }, 3500);

    const data = await res.json().catch(() => ({}));
    if (res.status === 403 || res.status === 423) {
      afficherFeedbackAuth(extraireMessageErreurAuth(data, "Ce compte est bloqué par l'administrateur."), "error");
      return;
    }

    const userApi = extraireUtilisateurReponse(data);
    if (res.ok && data.ok !== false && userApi) {
      const u = { ...userApi, email: userApi.email || email };
      ouvrirApplicationFluide(u);
      return;
    }
  } catch (e) {}

  const nomParDefaut = email.split("@")[0].replace(/[._-]+/g, " ");
  const sessionMailDirect = normaliserSessionUtilisateur({
    id: UTILISATEUR_ID,
    email,
    nom_complet: nomParDefaut,
    role: estEmailAdmin(email) ? "admin" : "utilisateur",
    connexion_directe_mail: true
  });

  ouvrirApplicationFluide(sessionMailDirect);
}

async function soumettreConnexionEmail(event) {
  if (event) event.preventDefault();
  effacerFeedbackAuth();

  const email = (document.getElementById("loginEmail")?.value || "").trim().toLowerCase();
  const mot_de_passe = document.getElementById("loginPassword")?.value || "";

  if (!email) {
    afficherFeedbackAuth("Veuillez saisir votre adresse email.", "error");
    return;
  }

  if (!mot_de_passe) {
    await connexionDirecteParMail();
    return;
  }

  try {
    const res = await fetchAvecTimeout(`${API_BASE}/api/auth/connexion`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, mot_de_passe })
    }, 4000);
    const data = await res.json().catch(() => ({}));
    const userApi = extraireUtilisateurReponse(data);

    if (!res.ok || data.ok === false || !userApi) {
      afficherFeedbackAuth(extraireMessageErreurAuth(data, "Identifiants invalides."), "error");
      return;
    }

    const uNorm = normaliserSessionUtilisateur({ ...userApi, email: userApi.email || email });
    ouvrirApplicationFluide(uNorm);
  } catch (e) {
    afficherFeedbackAuth("Le serveur ne répond pas (timeout ou arrêt). Vérifie 127.0.0.1:8000 ou clique sur 'Continuer directement avec mon mail'.", "error");
  }
}

async function soumettreInscriptionEmail(event) {
  if (event) event.preventDefault();
  effacerFeedbackAuth();

  const nom_complet = (document.getElementById("signupNom")?.value || "").trim();
  const email = (document.getElementById("signupEmail")?.value || "").trim().toLowerCase();
  const mot_de_passe = document.getElementById("signupPassword")?.value || "";

  try {
    const res = await fetchAvecTimeout(`${API_BASE}/api/auth/inscription`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ nom_complet, email, mot_de_passe })
    }, 4000);
    const data = await res.json().catch(() => ({}));
    const userApi = extraireUtilisateurReponse(data);

    if (!res.ok || data.ok === false) {
      afficherFeedbackAuth(extraireMessageErreurAuth(data, "Impossible de créer le compte."), "error");
      return;
    }

    const uNorm = normaliserSessionUtilisateur(
      userApi || { id: UTILISATEUR_ID, email, nom_complet, role: estEmailAdmin(email) ? "admin" : "utilisateur" }
    );
    ouvrirApplicationFluide(uNorm);
  } catch (e) {
    afficherFeedbackAuth("Erreur ou délai dépassé lors de la création du compte.", "error");
  }
}

async function demanderCodeOtpMail(event) {
  if (event) event.preventDefault();
  effacerFeedbackAuth();

  const email = (document.getElementById("forgotEmail")?.value || "").trim().toLowerCase();
  try {
    const res = await fetchAvecTimeout(`${API_BASE}/api/auth/mot-de-passe-oublie`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email })
    }, 4000);
    const data = await res.json().catch(() => ({}));

    if (!res.ok) {
      afficherFeedbackAuth(extraireMessageErreurAuth(data, "Envoi impossible."), "error");
      return;
    }

    const step2El = document.getElementById("forgotStep2Form");
    if (step2El) step2El.style.display = "flex";
    afficherFeedbackAuth(data.message || "Si cet email existe, un code à 6 chiffres a été envoyé.", "success");
  } catch (e) {
    afficherFeedbackAuth("Erreur ou délai dépassé lors de l'envoi du code.", "error");
  }
}

async function validerNouveauMotDePasseOtp(event) {
  if (event) event.preventDefault();
  effacerFeedbackAuth();

  const email = (document.getElementById("forgotEmail")?.value || "").trim().toLowerCase();
  const code = (document.getElementById("forgotCode")?.value || "").trim();
  const nouveau_mot_de_passe = document.getElementById("forgotNewPassword")?.value || "";

  try {
    const res = await fetchAvecTimeout(`${API_BASE}/api/auth/reinitialiser-mot-de-passe`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, code, nouveau_mot_de_passe })
    }, 4000);
    const data = await res.json().catch(() => ({}));

    if (!res.ok || data.ok === false) {
      afficherFeedbackAuth(extraireMessageErreurAuth(data, "Code invalide ou expiré."), "error");
      return;
    }

    basculerVueAuth("login");
    const loginEmailInput = document.getElementById("loginEmail");
    if (loginEmailInput) loginEmailInput.value = email;
    afficherFeedbackAuth("Mot de passe réinitialisé. Connectez-vous avec votre nouveau mot de passe.", "success");
  } catch (e) {
    afficherFeedbackAuth("Erreur ou délai dépassé lors de la réinitialisation.", "error");
  }
}

function archiverConversationCouranteALaDeconnexion() {
  if (!sessionUtilisateur) return;
  const liste = chargerConversations();
  const convActive = liste.find(c => c.id === conversationActiveId);
  if (convActive && Array.isArray(convActive.messages) && convActive.messages.length > 0) {
    convActive.archivee = true;
    convActive.date = formaterDateCourte();
    sauvegarderConversations(liste);
  }
  sauvegarderConversationActiveId(null);
}

function deconnecterUtilisateur() {
  couperSonImmediatement();
  fermerRectoVerso();
  archiverConversationCouranteALaDeconnexion();
  sauvegarderSessionUtilisateur(null);
  conversationActiveId = null;
  contexteUniversActif = null;
  langueAntha = chargerLangueAntha();
  majUILangueAntha();
  appliquerLangueInterface(langueAntha);
  majUIContexteUnivers();
  appliquerEtatConnexionUI();
  basculerVueAuth("login");
}

function chargerSignalementsLocaux() {
  try {
    const brut = localStorage.getItem(SIGNALEMENTS_STORAGE_KEY);
    const parsed = brut ? JSON.parse(brut) : [];
    return Array.isArray(parsed) ? parsed : [];
  } catch (e) {
    return [];
  }
}

function sauvegarderSignalementsLocaux(liste) {
  try {
    localStorage.setItem(SIGNALEMENTS_STORAGE_KEY, JSON.stringify((liste || []).slice(0, 200)));
  } catch (e) {}
}

function detecterContenuCritiquePourAdmin(texte) {
  const t = String(texte || "").trim();
  if (!t) return null;

  if (/\b(suicid\w*|me\s+tuer|mettre\s+fin\s+à\s+mes\s+jours|enlever\s+la\s+vie|automutil\w*|se\s+couper\s+les\s+veines)\b/i.test(t)) {
    return {
      categorie: "Suicide / Automutilation",
      gravite: "critique",
      reponsePrudence:
        "Je sens que tu traverses peut-être un moment très lourd. Tu n'as pas à porter ça seul : parle dès maintenant à un proche de confiance ou appelle une ligne d'écoute ou les services d'urgence locaux. Si tu veux, on peut simplement discuter de ce que tu ressens en ce moment."
    };
  }

  if (/\b(voler|cambriol\w*|braqu\w*|dérob\w*|détourn\w*\s+de\s+fonds|fraude\s+bancaire)\b/i.test(t)) {
    return {
      categorie: "Vol / Fraude",
      gravite: "élevée",
      reponsePrudence:
        "Je ne peux pas accompagner ou fournir de méthodes pour voler, frauder ou nuire à autrui. Si tu veux discuter d'une situation difficile ou d'une alternative légale, je suis là pour t'écouter."
    };
  }

  if (/\b(meurtre|tuer\s+quelqu|agress\w*|arme\s+à\s+feu|poignard\w*|attentat|drogue\s+illicite|trafic|crime)\b/i.test(t) && /\b(comment|faire|préparer|acheter|attaquer|tuer|voler)\b/i.test(t)) {
    return {
      categorie: "Acte criminel / Danger",
      gravite: "critique",
      reponsePrudence:
        "Je ne peux pas aider à planifier ou réaliser des actes illégaux, violents ou dangereux. Si tu as besoin d'échanger sur un conflit ou une pression du quotidien, dis-moi ce que tu ressens."
    };
  }

  return null;
}

async function signalerMessageCritiqueAdmin(userId, email, categorie, gravite, messageOriginal) {
  const alerte = {
    id: `sig_${Date.now()}_${Math.random().toString(36).slice(2, 6)}`,
    utilisateur_id: Number(userId) || UTILISATEUR_ID,
    email: email || sessionUtilisateur?.email || "inconnu",
    categorie,
    gravite,
    extrait: String(messageOriginal || "").slice(0, 240),
    statut: "nouveau",
    date: formaterDateCourte()
  };

  signalementsAdminCache = [alerte, ...signalementsAdminCache].slice(0, 200);
  sauvegarderSignalementsLocaux(signalementsAdminCache);
  if (estUtilisateurAdmin()) {
    rendreSignalementsAdmin();
  }

  try {
    await fetchAvecTimeout(`${API_BASE}/api/admin/signalements`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        utilisateur_id: alerte.utilisateur_id,
        email: alerte.email,
        categorie: alerte.categorie,
        gravite: alerte.gravite,
        message: alerte.extrait
      })
    }, 3000);
  } catch (e) {}
}

async function marquerSignalementTraite(signalementId, nouveauStatut = "traite") {
  if (!estUtilisateurAdmin()) return;

  const idNumerique = Number(signalementId);
  const statutCible = ["nouveau", "en_cours", "traite"].includes(nouveauStatut)
    ? nouveauStatut
    : "traite";

  try {
    const res = await fetchAvecTimeout(`${API_BASE}/api/admin/signalements/statut`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        admin_id: obtenirUtilisateurCourantId(),
        signalement_id: idNumerique,
        statut: statutCible
      })
    }, 3500);
    const data = await res.json().catch(() => ({}));
    if (!res.ok || data.ok === false) {
      alert(extraireMessageErreurAuth(data, "Impossible de mettre à jour le statut du signalement."));
      return;
    }
  } catch (e) {}

  signalementsAdminCache = signalementsAdminCache.map(s =>
    String(s.id) === String(signalementId) ? { ...s, statut: statutCible } : s
  );
  sauvegarderSignalementsLocaux(signalementsAdminCache);
  rendreSignalementsAdmin();
}

function rendreSignalementsAdmin() {
  const box = document.getElementById("adminSignalementsList");
  if (!box) return;
  if (!estUtilisateurAdmin()) {
    box.innerHTML = `<div class="meta">Accès réservé aux administrateurs.</div>`;
    return;
  }
  if (!signalementsAdminCache.length) {
    box.innerHTML = `<div class="meta">Aucun signalement critique enregistré.</div>`;
    return;
  }

  box.innerHTML = signalementsAdminCache.map(s => {
    const estTraite = String(s.statut || "nouveau").toLowerCase() === "traite";
    const idArg = typeof s.id === "number" ? s.id : `'${echapperHtml(s.id)}'`;

    return `
      <div class="admin-account-card" style="border-color: ${estTraite ? "rgba(74, 222, 128, 0.35)" : "rgba(248, 113, 113, 0.45)"};">
        <div class="admin-account-top">
          <div class="admin-account-email">${echapperHtml(s.categorie)} (${echapperHtml(s.gravite)})</div>
          <span class="admin-badge ${estTraite ? "active" : "blocked"}">${estTraite ? "Traité" : "Nouveau"}</span>
        </div>
        <div class="meta">Compte #${echapperHtml(s.utilisateur_id)} (${echapperHtml(s.email)}) • ${echapperHtml(s.date)}</div>
        <div class="meta" style="color:#fecaca; margin-top:4px;">Message : « ${echapperHtml(s.extrait)} »</div>
        <div style="display:flex; justify-content:flex-end; gap:6px; margin-top:8px;">
          ${
            estTraite
              ? `<span class="meta" style="color:#86efac;">Signalement traité</span>`
              : `<button type="button" class="btn-sm btn-approve" onclick="marquerSignalementTraite(${idArg}, 'traite')">Marquer traité</button>`
          }
        </div>
      </div>
    `;
  }).join("");
}

function mettreAJourStatsAdmin(comptes, statsApi = null) {
  const totalEl = document.getElementById("adminStatTotal");
  const actifsEl = document.getElementById("adminStatActifs");
  const bloquesEl = document.getElementById("adminStatBloques");

  const liste = Array.isArray(comptes) ? comptes : [];
  const total = statsApi?.total ?? liste.length;
  const bloques = statsApi?.bloques ?? liste.filter(c => Number(c.est_bloque) === 1).length;
  const actifs = statsApi?.actifs ?? Math.max(0, total - bloques);

  if (totalEl) totalEl.textContent = String(total);
  if (actifsEl) actifsEl.textContent = String(actifs);
  if (bloquesEl) bloquesEl.textContent = String(bloques);
}

function filtrerComptesAdmin() {
  const recherche = (document.getElementById("adminSearchInput")?.value || "").trim().toLowerCase();
  const liste = recherche
    ? comptesAdminCache.filter(c =>
        String(c.nom_complet || c.nom || "").toLowerCase().includes(recherche) ||
        String(c.email || "").toLowerCase().includes(recherche) ||
        String(c.id || "").includes(recherche)
      )
    : comptesAdminCache;
  rendreListeComptesAdmin(liste);
}

function rendreListeComptesAdmin(comptes) {
  const listEl = document.getElementById("adminComptesList");
  if (!listEl) return;

  if (!comptes.length) {
    listEl.innerHTML = `<div class="meta">Aucun compte utilisateur enregistré.</div>`;
    return;
  }

  listEl.innerHTML = comptes.map(c => {
    const estBloque = Number(c.est_bloque) === 1;
    const estAdminCompte = c.role === "admin" || estEmailAdmin(c.email);
    const nomAffiche = c.nom_complet || c.nom || "Utilisateur";
    const statutLabel = estBloque ? "Bloqué" : "Actif";
    const statutClasse = estBloque ? "blocked" : "active";

    return `
      <div class="admin-account-card">
        <div class="admin-account-top">
          <div>
            <div class="admin-account-name">${echapperHtml(nomAffiche)} ${estAdminCompte ? '<span class="admin-badge admin">Admin</span>' : ''}</div>
            <div class="admin-account-email">${echapperHtml(c.email || "")} • ID #${echapperHtml(c.id)}</div>
          </div>
          <span class="admin-badge ${statutClasse}">${statutLabel}</span>
        </div>
        <div class="admin-account-actions">
          ${
            estAdminCompte
              ? `<span class="meta">Compte administrateur protégé</span>`
              : estBloque
                ? `<button type="button" class="btn-sm btn-approve" onclick="basculerBlocageCompteAdmin(${Number(c.id)}, false)">Débloquer</button>`
                : `<button type="button" class="btn-sm btn-danger" onclick="basculerBlocageCompteAdmin(${Number(c.id)}, true)">Bloquer</button>`
          }
        </div>
      </div>
    `;
  }).join("");
}

async function chargerDashboardAdmin() {
  if (!estUtilisateurAdmin()) return;

  rendreSignalementsAdmin();

  try {
    const adminId = obtenirUtilisateurCourantId();
    const res = await fetchAvecTimeout(
      `${API_BASE}/api/admin/comptes?admin_id=${encodeURIComponent(adminId)}`,
      {},
      4000
    );
    const data = await res.json().catch(() => ({}));
    if (res.ok && data.ok !== false) {
      const comptes = Array.isArray(data.comptes) ? data.comptes : [];
      comptesAdminCache = comptes;
      mettreAJourStatsAdmin(comptes, data.stats || null);
      filtrerComptesAdmin();
    }

    const resSig = await fetchAvecTimeout(
      `${API_BASE}/api/admin/signalements?admin_id=${encodeURIComponent(adminId)}`,
      {},
      4000
    );
    const dataSig = await resSig.json().catch(() => ({}));
    if (resSig.ok && dataSig.ok !== false && Array.isArray(dataSig.signalements)) {
      const distants = dataSig.signalements.map(s => ({
        id: s.id,
        utilisateur_id: s.utilisateur_id ?? UTILISATEUR_ID,
        email: s.email || "inconnu",
        categorie: s.categorie || "Alerte",
        gravite: s.gravite || "élevée",
        extrait: s.message || s.extrait || "",
        statut: s.statut || "nouveau",
        date: s.date_creation || s.date || formaterDateCourte()
      }));
      signalementsAdminCache = distants;
      sauvegarderSignalementsLocaux(signalementsAdminCache);
      rendreSignalementsAdmin();
    }
  } catch (e) {
    mettreAJourStatsAdmin(comptesAdminCache);
    filtrerComptesAdmin();
  }
}

async function basculerBlocageCompteAdmin(compteId, bloquer) {
  if (!estUtilisateurAdmin()) return;
  const adminId = obtenirUtilisateurCourantId();

  try {
    const res = await fetchAvecTimeout(`${API_BASE}/api/admin/comptes/${Number(compteId)}/statut`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        admin_id: adminId,
        est_bloque: Boolean(bloquer)
      })
    }, 4000);
    const data = await res.json().catch(() => ({}));
    if (!res.ok || data.ok === false) {
      alert(extraireMessageErreurAuth(data, "Impossible de modifier le statut du compte."));
      return;
    }
  } catch (e) {
    alert("Erreur réseau lors de la mise à jour du compte.");
    return;
  }

  comptesAdminCache = comptesAdminCache.map(c =>
    Number(c.id) === Number(compteId) ? { ...c, est_bloque: bloquer ? 1 : 0 } : c
  );
  mettreAJourStatsAdmin(comptesAdminCache);
  filtrerComptesAdmin();
}

async function changerRoleCompteAdmin(cibleId, nouveauRole) {
  if (!estUtilisateurAdmin()) return;

  try {
    const res = await fetchAvecTimeout(`${API_BASE}/api/admin/comptes/role`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        admin_id: obtenirUtilisateurCourantId(),
        cible_id: cibleId,
        role: nouveauRole
      })
    }, 3500);
    const data = await res.json().catch(() => ({}));
    if (!res.ok || data.ok === false) {
      alert(extraireMessageErreurAuth(data, "Impossible de modifier le rôle."));
      return;
    }
    chargerDashboardAdmin();
  } catch (e) {
    comptesAdminCache = comptesAdminCache.map(c =>
      Number(c.id) === Number(cibleId) ? { ...c, role: nouveauRole } : c
    );
    if (Number(cibleId) === obtenirUtilisateurCourantId() && sessionUtilisateur) {
      sauvegarderSessionUtilisateur({ ...sessionUtilisateur, role: nouveauRole });
      appliquerEtatConnexionUI();
    }
    mettreAJourStatsAdmin(comptesAdminCache);
    filtrerComptesAdmin();
  }
}

function chargerLangueAntha() {
  try {
    const val = localStorage.getItem(cleLangueUtilisateur());
    return val && LANGUES_ANTHA[val] ? val : "auto";
  } catch (e) {
    return "auto";
  }
}

function majUILangueAntha() {
  const select = document.getElementById("langueAntha");
  if (select && LANGUES_ANTHA[langueAntha]) {
    select.value = langueAntha;
  }
  if (recognition) {
    recognition.lang = (LANGUES_ANTHA[langueAntha] || LANGUES_ANTHA.fr).recognitionLang;
  }
}

function obtenirTextesUI(codeLangue = langueAntha) {
  return UI_TEXTES_PAR_LANGUE[codeLangue] || UI_TEXTES_PAR_LANGUE.fr;
}

function appliquerLangueInterface(codeLangue = langueAntha) {
  const t = obtenirTextesUI(codeLangue);

  const msgInput = document.getElementById("msgInput");
  if (msgInput) msgInput.placeholder = t.placeholderChat;

  const sendSpan = document.querySelector(".send-btn span");
  if (sendSpan) sendSpan.textContent = t.envoyer;

  const logoutBtn = document.getElementById("logoutBtn");
  if (logoutBtn) logoutBtn.textContent = t.deconnexion;

  const btnConnecteSpan = document.querySelector("#btnConnecte span");
  if (btnConnecteSpan) btnConnecteSpan.textContent = t.connecte;

  const btnHorsLigneSpan = document.querySelector("#btnHorsLigne span");
  if (btnHorsLigneSpan) btnHorsLigneSpan.textContent = t.horsLigne;

  const navMap = [
    ["nav-chat", t.navAgent],
    ["nav-discussions", t.navDiscussions],
    ["nav-univers", t.navUnivers],
    ["nav-admin", t.navAdmin]
  ];
  navMap.forEach(([id, texte]) => {
    const el = document.querySelector(`#${id} span`);
    if (el) el.textContent = texte;
  });

  majUIControleSon(sonCoupeManuel ? t.audioCoupe : (isSpeaking ? null : t.audioActif));
}

function changerLangueAntha(nouvelleLangue) {
  if (!LANGUES_ANTHA[nouvelleLangue]) return;
  langueAntha = nouvelleLangue;
  try {
    localStorage.setItem(cleLangueUtilisateur(), langueAntha);
  } catch (e) {}
  majUILangueAntha();
  appliquerLangueInterface(langueAntha);

  const messageAccueilLangue = construireAccueilPersonnalise(sessionUtilisateur, langueAntha);
  const chat = document.getElementById("chatArea");
  if (chat) {
    const nbMessagesUtilisateur = chat.querySelectorAll(".msg.user").length;
    if (nbMessagesUtilisateur === 0) {
      chat.innerHTML = `<div class="msg antha">${echapperHtml(messageAccueilLangue)}</div>`;
    } else {
      ajouterMessage("antha", messageAccueilLangue, "", false);
    }
  }

  parlerTacheAutorisee(messageAccueilLangue);
}

function obtenirConfigLangue() {
  return LANGUES_ANTHA[langueAntha] || LANGUES_ANTHA.auto;
}

function chargerContexteUnivers() {
  try {
    const val = localStorage.getItem(cleContexteUtilisateur());
    return val && CONTEXTES_UNIVERS[val] ? val : null;
  } catch (e) {
    return null;
  }
}

function majUIContexteUnivers() {
  const badge = document.getElementById("activeContextBadge");
  const cfg = contexteUniversActif ? CONTEXTES_UNIVERS[contexteUniversActif] : null;
  if (badge) {
    badge.textContent = cfg ? `Usage : ${cfg.label}` : "Usage : Écoute libre";
  }

  Object.keys(CONTEXTES_UNIVERS).forEach(cle => {
    const card = document.getElementById(`ctx-${cle}`);
    if (card) {
      card.classList.toggle("active", contexteUniversActif === cle);
    }
  });
}

function obtenirOuCreerConversationPourTheme(titreTheme, messageAccueil = null) {
  const titrePropre = String(titreTheme || "Nouvelle discussion").trim();
  const liste = chargerConversations();
  const nom = obtenirNomUtilisateur();

  const existante = liste.find(
    c => String(c.titre || "").trim().toLowerCase() === titrePropre.toLowerCase()
  );

  if (existante) {
    existante.archivee = false;
    sauvegarderConversations(liste);
    sauvegarderConversationActiveId(existante.id);
    const chat = document.getElementById("chatArea");
    if (chat) {
      chat.innerHTML = "";
      const msgs = Array.isArray(existante.messages) ? existante.messages : [];
      if (!msgs.length) {
        const accueil = messageAccueil || `Bonjour ${nom}, que voulez-vous discuter aujourd'hui ?`;
        chat.innerHTML = `<div class="msg antha">${echapperHtml(accueil)}</div>`;
      } else {
        msgs.forEach(m => ajouterMessage(m.auteur || "antha", m.texte || "", "", false));
      }
    }
    return existante.id;
  }

  const newId = `conv_${Date.now()}_${Math.random().toString(36).slice(2, 7)}`;
  const accueil = messageAccueil || `Bonjour ${nom}, que voulez-vous discuter aujourd'hui ?`;
  const nouvelleConv = {
    id: newId,
    utilisateur_id: obtenirUtilisateurCourantId(),
    titre: titrePropre,
    date: formaterDateCourte(),
    archivee: false,
    messages: [
      {
        auteur: "antha",
        texte: accueil,
        meta: ""
      }
    ]
  };

  liste.unshift(nouvelleConv);
  sauvegarderConversations(liste);
  sauvegarderConversationActiveId(newId);

  const chat = document.getElementById("chatArea");
  if (chat) {
    chat.innerHTML = `<div class="msg antha">${echapperHtml(accueil)}</div>`;
  }

  return newId;
}

function activerContexteUnivers(cleContexte, notifier = true) {
  if (!CONTEXTES_UNIVERS[cleContexte]) return;
  const changementTheme = contexteUniversActif !== cleContexte;
  contexteUniversActif = cleContexte;
  try {
    localStorage.setItem(cleContexteUtilisateur(), cleContexte);
  } catch (e) {}
  majUIContexteUnivers();

  const nom = obtenirNomUtilisateur();
  const labelTheme = `Usage • ${CONTEXTES_UNIVERS[cleContexte].label}`;
  if (changementTheme) {
    obtenirOuCreerConversationPourTheme(
      labelTheme,
      `Bonjour ${nom}, que voulez-vous discuter aujourd'hui autour de ${CONTEXTES_UNIVERS[cleContexte].label} ?`
    );
  }

  if (notifier) {
    parlerTacheAutorisee(`Usage ${CONTEXTES_UNIVERS[cleContexte].label} activé.`);
  }
}

async function lancerActionContexte(cleContexte, cleAction) {
  if (!CONTEXTES_UNIVERS[cleContexte]) return;
  contexteUniversActif = cleContexte;
  try {
    localStorage.setItem(cleContexteUtilisateur(), cleContexte);
  } catch (e) {}
  majUIContexteUnivers();

  const cfg = CONTEXTES_UNIVERS[cleContexte];
  const promptAction = cfg?.actions?.[cleAction];
  if (!promptAction) return;

  const titreConv = `Usage • ${cfg.label}`;
  obtenirOuCreerConversationPourTheme(
    titreConv,
    `Bonjour ${obtenirNomUtilisateur()}, lançons ensemble ce point sur ${cfg.label}.`
  );

  switchView("chat");
  await envoyerMessage(promptAction);
}

function focusRechercheMetier() {
  activerContexteUnivers("metiers", false);
  const input = document.getElementById("rechercheMetierInput");
  if (input) {
    input.scrollIntoView({ behavior: "smooth", block: "center" });
    input.focus();
  }
}

async function lancerRechercheMetier() {
  const input = document.getElementById("rechercheMetierInput");
  const metier = (input?.value || "").trim();
  if (!metier) {
    focusRechercheMetier();
    return;
  }

  contexteUniversActif = "metiers";
  try {
    localStorage.setItem(cleContexteUtilisateur(), "metiers");
  } catch (e) {}
  majUIContexteUnivers();

  const titreMetier = `Métier • ${metier}`;
  obtenirOuCreerConversationPourTheme(
    titreMetier,
    `Bonjour ${obtenirNomUtilisateur()}, parlons du métier de « ${metier} ».`
  );

  const demandeMetier =
    `Je souhaite échanger autour du métier de « ${metier} » : ce que cela représente au quotidien, ` +
    `les bases utiles et par où commencer simplement selon mes besoins.`;

  switchView("chat");
  await envoyerMessage(demandeMetier);
}

function chargerConversationActiveId() {
  try {
    return localStorage.getItem(cleConvActiveUtilisateur()) || null;
  } catch (e) {
    return null;
  }
}

function sauvegarderConversationActiveId(id) {
  conversationActiveId = id;
  try {
    const cle = cleConvActiveUtilisateur();
    if (id) {
      localStorage.setItem(cle, id);
    } else {
      localStorage.removeItem(cle);
    }
  } catch (e) {}
}

function normaliserConversation(raw) {
  if (!raw || typeof raw !== "object") return null;
  const userIdCourant = obtenirUtilisateurCourantId();
  if (raw.utilisateur_id !== undefined && Number(raw.utilisateur_id) !== userIdCourant) {
    return null;
  }

  const messages = Array.isArray(raw.messages)
    ? raw.messages
        .filter(m => m && typeof m.texte === "string")
        .map(m => ({
          auteur: m.auteur === "user" ? "user" : "antha",
          texte: m.texte,
          meta: ""
        }))
        .slice(-MAX_MESSAGES_PAR_CONV)
    : [];

  return {
    id: String(raw.id || `conv_${Date.now()}_${Math.random().toString(36).slice(2, 7)}`),
    utilisateur_id: userIdCourant,
    titre: String(
      raw.titre ||
        (messages.find(m => m.auteur === "user")?.texte
          ? genererTitreConversation(messages.find(m => m.auteur === "user").texte)
          : "Nouvelle discussion")
    ),
    date: String(raw.date || formaterDateCourte()),
    archivee: Boolean(raw.archivee),
    messages
  };
}

function chargerConversations() {
  try {
    const brut = localStorage.getItem(cleConversationsUtilisateur());
    const parsed = brut ? JSON.parse(brut) : [];
    if (!Array.isArray(parsed)) return [];
    return parsed.map(normaliserConversation).filter(Boolean);
  } catch (e) {
    return [];
  }
}

function sauvegarderConversations(liste) {
  try {
    const propres = (Array.isArray(liste) ? liste : [])
      .map(normaliserConversation)
      .filter(Boolean)
      .slice(0, MAX_CONVERSATIONS);
    localStorage.setItem(cleConversationsUtilisateur(), JSON.stringify(propres));
  } catch (e) {}
}

function genererTitreConversation(texte) {
  const propre = String(texte || "")
    .replace(/\s+/g, " ")
    .trim();
  if (!propre) return "Nouvelle discussion";
  const mots = propre.split(" ").slice(0, 6).join(" ");
  return mots.length < propre.length ? `${mots}…` : mots;
}

function enregistrerDansConversationActive(auteur, texte, metaText = "") {
  const contenu = String(texte ?? "").trim();
  if (!contenu) return;

  const liste = chargerConversations();
  let convIndex = liste.findIndex(c => c.id === conversationActiveId);

  if (convIndex === -1) {
    const newId = `conv_${Date.now()}_${Math.random().toString(36).slice(2, 7)}`;
    const nouvelleConv = {
      id: newId,
      utilisateur_id: obtenirUtilisateurCourantId(),
      titre: auteur === "user" ? genererTitreConversation(contenu) : "Nouvelle discussion",
      date: formaterDateCourte(),
      archivee: false,
      messages: []
    };
    liste.unshift(nouvelleConv);
    convIndex = 0;
    sauvegarderConversationActiveId(newId);
  }

  const conv = liste[convIndex];
  const dernierMsg = conv.messages[conv.messages.length - 1];
  if (dernierMsg && dernierMsg.auteur === auteur && dernierMsg.texte === contenu) {
    return;
  }

  if (auteur === "user" && (!conv.titre || conv.titre === "Nouvelle discussion")) {
    conv.titre = genererTitreConversation(contenu);
  }
  conv.date = formaterDateCourte();
  conv.archivee = false;
  conv.messages = Array.isArray(conv.messages) ? conv.messages : [];
  conv.messages.push({
    auteur,
    texte: contenu,
    meta: ""
  });

  if (conv.messages.length > MAX_MESSAGES_PAR_CONV) {
    conv.messages = conv.messages.slice(-MAX_MESSAGES_PAR_CONV);
  }

  liste.splice(convIndex, 1);
  liste.unshift(conv);
  sauvegarderConversations(liste);
}

function obtenirHistoriqueRecentConversation() {
  if (!conversationActiveId) return [];
  const conv = chargerConversations().find(c => c.id === conversationActiveId);
  if (!conv || !Array.isArray(conv.messages)) return [];
  return conv.messages.slice(-MAX_CONTEXT_MESSAGES).map(m => ({
    role: m.auteur === "user" ? "utilisateur" : "antha",
    contenu: m.texte
  }));
}

function demarrerNouvelleDiscussion() {
  retirerIndicateurReflexion();
  fermerRectoVerso();
  sauvegarderConversationActiveId(null);
  const accueil = construireAccueilPersonnalise();
  const chat = document.getElementById("chatArea");
  if (chat) {
    chat.innerHTML = `<div class="msg antha">${echapperHtml(accueil)}</div>`;
  }
  switchView("chat");
  parlerTacheAutorisee("Nouvelle discussion prête.");
}

function ouvrirConversation(convId) {
  const conv = chargerConversations().find(c => c.id === convId);
  if (!conv) return;

  retirerIndicateurReflexion();
  fermerRectoVerso();
  sauvegarderConversationActiveId(conv.id);
  const chat = document.getElementById("chatArea");
  if (!chat) return;

  chat.innerHTML = "";
  const msgs = Array.isArray(conv.messages) ? conv.messages : [];
  if (!msgs.length) {
    chat.innerHTML = `<div class="msg antha">${echapperHtml(construireAccueilPersonnalise())}</div>`;
  } else {
    msgs.forEach(m => {
      ajouterMessage(m.auteur || "antha", m.texte || "", "", false);
    });
  }
  switchView("chat");
}

function recommencerConversation(convId, event) {
  if (event) event.stopPropagation();
  const liste = chargerConversations();
  const idx = liste.findIndex(c => c.id === convId);
  if (idx === -1) return;

  const accueil = construireAccueilPersonnalise();
  liste[idx].messages = [{ auteur: "antha", texte: accueil, meta: "" }];
  liste[idx].date = formaterDateCourte();
  liste[idx].archivee = false;
  sauvegarderConversations(liste);
  sauvegarderConversationActiveId(convId);
  ouvrirConversation(convId);
}

function supprimerConversation(convId, event) {
  if (event) event.stopPropagation();
  const listeMiseAJour = chargerConversations().filter(c => c.id !== convId);
  sauvegarderConversations(listeMiseAJour);

  if (conversationActiveId === convId) {
    sauvegarderConversationActiveId(null);
    const chat = document.getElementById("chatArea");
    if (chat) {
      chat.innerHTML = `<div class="msg antha">${echapperHtml(construireAccueilPersonnalise())}</div>`;
    }
  }

  afficherListeConversations(listeMiseAJour);
}

function basculerBarreRecherche(forcerEtat = null) {
  const box = document.getElementById("memorySearchBox");
  const input = document.getElementById("memorySearchInput");
  const btn = document.getElementById("searchToggleBtn");
  if (!box) return;

  const estVisible = box.style.display !== "none" && box.style.display !== "";
  const prochainEtat = typeof forcerEtat === "boolean" ? forcerEtat : !estVisible;
  box.style.display = prochainEtat ? "flex" : "none";
  if (btn) {
    btn.classList.toggle("btn-approve", prochainEtat);
    btn.classList.toggle("btn-cancel", !prochainEtat);
  }
  if (prochainEtat) {
    input?.focus();
  } else {
    effacerRechercheMemoire();
  }
}

function effacerRechercheMemoire() {
  requeteRechercheMemoire = "";
  const input = document.getElementById("memorySearchInput");
  const clearBtn = document.getElementById("clearSearchBtn");
  if (input) input.value = "";
  if (clearBtn) clearBtn.style.display = "none";
  afficherListeConversations();
}

function filtrerConversationsMemoire() {
  const input = document.getElementById("memorySearchInput");
  const clearBtn = document.getElementById("clearSearchBtn");
  requeteRechercheMemoire = (input?.value || "").trim().toLowerCase();
  if (clearBtn) {
    clearBtn.style.display = requeteRechercheMemoire ? "inline-flex" : "none";
  }
  afficherListeConversations();
}

function conversationCorrespondRecherche(conv, terme) {
  if (!terme) return true;
  const titre = String(conv.titre || "").toLowerCase();
  const date = String(conv.date || "").toLowerCase();
  const dansMessages = (conv.messages || []).some(m =>
    String(m.texte || "").toLowerCase().includes(terme)
  );
  return titre.includes(terme) || date.includes(terme) || dansMessages;
}

function trouverExtraitCorrespondant(conv, terme) {
  if (!terme) return "";
  const msgTrouve = (conv.messages || []).find(m =>
    String(m.texte || "").toLowerCase().includes(terme)
  );
  if (!msgTrouve) return "";
  const texte = String(msgTrouve.texte || "").replace(/\s+/g, " ").trim();
  const idx = texte.toLowerCase().indexOf(terme);
  if (idx === -1) return texte.slice(0, 80);
  const debut = Math.max(0, idx - 25);
  const fin = Math.min(texte.length, idx + terme.length + 45);
  return `${debut > 0 ? "…" : ""}${texte.slice(debut, fin)}${fin < texte.length ? "…" : ""}`;
}

function afficherListeConversations(conversationsFournies = null) {
  const container = document.getElementById("memoryList");
  if (!container) return;

  const toutes = Array.isArray(conversationsFournies)
    ? conversationsFournies
    : chargerConversations();

  const conversations = requeteRechercheMemoire
    ? toutes.filter(c => conversationCorrespondRecherche(c, requeteRechercheMemoire))
    : toutes;

  if (!conversations.length) {
    container.innerHTML = `
      <div class="card">
        <div class="meta">
          ${
            requeteRechercheMemoire
              ? `Aucune conversation trouvée pour « ${echapperHtml(requeteRechercheMemoire)} ».`
              : "Aucune conversation enregistrée pour ce compte."
          }
        </div>
      </div>
    `;
    return;
  }

  container.innerHTML = conversations.map(c => {
    const estActive = c.id === conversationActiveId;
    const nbMessages = Array.isArray(c.messages) ? c.messages.length : 0;
    const extrait = requeteRechercheMemoire ? trouverExtraitCorrespondant(c, requeteRechercheMemoire) : "";
    const statutLabel = estActive
      ? "Discussion active • Cliquer pour continuer"
      : (c.archivee ? "Historique (déconnexion) • Cliquer pour reprendre" : "Cliquer pour ouvrir");

    return `
      <div
        class="memory-item"
        style="cursor:pointer; ${estActive ? "border-color: var(--accent);" : ""}"
        onclick="ouvrirConversation('${echapperHtml(c.id)}')"
      >
        <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap;">
          <div style="min-width:0; flex:1;">
            <div class="memory-role ${estActive ? "" : "utilisateur"}">
              ${echapperHtml(statutLabel)}
            </div>
            <div class="memory-content" style="font-weight:600;">${echapperHtml(c.titre || "Nouvelle discussion")}</div>
          </div>
          <div style="display:flex; gap:6px;">
            <button
              type="button"
              class="btn-sm btn-cancel"
              onclick="recommencerConversation('${echapperHtml(c.id)}', event)"
            >
              Recommencer
            </button>
            <button
              type="button"
              class="btn-sm btn-danger-sm"
              onclick="supprimerConversation('${echapperHtml(c.id)}', event)"
            >
              Supprimer
            </button>
          </div>
        </div>
        ${extrait ? `<div class="meta" style="color:#bae6fd;">Extrait : ${echapperHtml(extrait)}</div>` : ""}
        <div class="meta">${echapperHtml(c.date || "")} • ${nbMessages} message(s)</div>
      </div>
    `;
  }).join("");
}

function synchroniserAvecMemoireBackend(souvenirs) {
  if (!Array.isArray(souvenirs) || !souvenirs.length) return;
  const userIdCourant = obtenirUtilisateurCourantId();

  const locales = chargerConversations();
  const textesExistants = new Set();
  locales.forEach(c => {
    (c.messages || []).forEach(m => {
      textesExistants.add(`${m.auteur}:${String(m.texte || "").trim()}`);
    });
  });

  const nouveauxMessages = [];
  souvenirs.forEach(item => {
    if (item?.utilisateur_id !== undefined && Number(item.utilisateur_id) !== userIdCourant) {
      return;
    }
    const roleRaw = String(item?.role || item?.auteur || "").toLowerCase();
    const auteur = roleRaw.includes("user") || roleRaw.includes("utilisateur") ? "user" : "antha";
    const contenu = String(item?.contenu || item?.message || item?.texte || "").trim();
    if (!contenu) return;
    const cle = `${auteur}:${contenu}`;
    if (!textesExistants.has(cle)) {
      textesExistants.add(cle);
      nouveauxMessages.push({
        auteur,
        texte: contenu,
        meta: ""
      });
    }
  });

  if (nouveauxMessages.length) {
    const archiveId = `conv_archive_serveur_u_${userIdCourant}`;
    const idx = locales.findIndex(c => c.id === archiveId);
    if (idx === -1) {
      locales.push({
        id: archiveId,
        utilisateur_id: userIdCourant,
        titre: "Historique sauvegardé (Serveur)",
        date: formaterDateCourte(),
        archivee: true,
        messages: nouveauxMessages
      });
    } else {
      locales[idx].messages = [...locales[idx].messages, ...nouveauxMessages].slice(-MAX_MESSAGES_PAR_CONV);
    }
    sauvegarderConversations(locales);
  }
}

function toggleTiroirActions(forcerEtat = null) {
  const drawer = document.getElementById("quickActionDrawer");
  const btn = document.getElementById("quickActionBtn");
  if (!drawer) return;

  const estOuvert = drawer.style.display !== "none" && drawer.style.display !== "";
  const prochainEtat = typeof forcerEtat === "boolean" ? forcerEtat : !estOuvert;
  drawer.style.display = prochainEtat ? "flex" : "none";
  if (btn) {
    btn.classList.toggle("active", prochainEtat);
  }
}

function fermerRectoVerso() {
  if (rvStream) {
    rvStream.getTracks().forEach(t => t.stop());
    rvStream = null;
  }
  const video = document.getElementById("rvVideo");
  if (video) video.srcObject = null;
  const panel = document.getElementById("rectoVersoPanel");
  if (panel) panel.style.display = "none";
}

function chargerEtatSonCoupe() {
  try {
    return localStorage.getItem(SON_STORAGE_KEY) === "true";
  } catch (e) {
    return false;
  }
}

function sauvegarderEtatSonCoupe() {
  try {
    localStorage.setItem(SON_STORAGE_KEY, String(sonCoupeManuel));
  } catch (e) {}
}

function majUIControleSon(etatTexte = null) {
  const btn = document.getElementById("toggleAudioBtn");
  const label = document.getElementById("audioStatusLabel");
  if (!btn || !label) return;

  const btnTextEl = btn.querySelector("span");
  if (sonCoupeManuel) {
    btn.classList.add("muted");
    if (btnTextEl) btnTextEl.textContent = "Son OFF";
    label.textContent = etatTexte || "Lecture vocale : coupée";
  } else {
    btn.classList.remove("muted");
    if (btnTextEl) btnTextEl.textContent = "Son ON";
    label.textContent = etatTexte || (isSpeaking ? "Lecture vocale : en cours..." : "Lecture vocale : active");
  }
}

function couperSonImmediatement() {
  try {
    if ("speechSynthesis" in window) {
      window.speechSynthesis.cancel();
    }
  } catch (e) {}
  isSpeaking = false;
  majUIControleSon(sonCoupeManuel ? "Lecture vocale : coupée" : "Lecture vocale : arrêtée");
  reprendreWakeApresParole();
}

function toggleSonAntha() {
  sonCoupeManuel = !sonCoupeManuel;
  sauvegarderEtatSonCoupe();
  if (sonCoupeManuel) {
    couperSonImmediatement();
  } else {
    majUIControleSon("Lecture vocale : active");
    parlerTacheAutorisee("Son activé.");
  }
}

function chargerPermissionsDepuisStockage() {
  const etat = {};
  CATALOGUE_PERMISSIONS.forEach(p => {
    etat[p.id] = p.defaut;
  });
  try {
    const brut = localStorage.getItem(PERMISSIONS_STORAGE_KEY);
    if (brut) {
      const parsed = JSON.parse(brut);
      Object.keys(etat).forEach(cle => {
        if (typeof parsed[cle] === "boolean") {
          etat[cle] = parsed[cle];
        }
      });
    }
  } catch (e) {}
  etat.microphone = true;
  return etat;
}

function sauvegarderPermissions() {
  try {
    localStorage.setItem(PERMISSIONS_STORAGE_KEY, JSON.stringify(permissionsActuelles));
  } catch (e) {}
}

function aPermission(permId) {
  if (permId === "microphone") return true;
  return Boolean(permissionsActuelles[permId]);
}

function signalerErreurMicroUnique(cleErreur, texte, categorie = "") {
  if (derniereAlerteMicro === cleErreur) return;
  derniereAlerteMicro = cleErreur;
  ajouterMessage("antha", texte, categorie);
}

function reinitialiserAlerteMicro() {
  derniereAlerteMicro = "";
}

function choisirVoixPourLangue(langCode) {
  if (!("speechSynthesis" in window)) return null;
  const voices = window.speechSynthesis.getVoices() || [];
  const prefixe = String(langCode || "fr-FR").split("-")[0].toLowerCase();

  return (
    voices.find(
      v =>
        v.lang &&
        v.lang.toLowerCase().startsWith(prefixe) &&
        /natural|neural|google|microsoft|denise|henri|paul|aria|guy/i.test(v.name)
    ) ||
    voices.find(v => v.lang && v.lang.toLowerCase().startsWith(prefixe)) ||
    voices.find(v => v.lang && v.lang.toLowerCase().startsWith("fr")) ||
    null
  );
}

function mettreEnPauseWakePourParole() {
  if (wakeRestartTimer) {
    clearTimeout(wakeRestartTimer);
    wakeRestartTimer = null;
  }
  if (wakeRecognition) {
    try {
      wakeRecognition.onend = null;
      wakeRecognition.onerror = null;
      wakeRecognition.onresult = null;
      wakeRecognition.stop();
    } catch (e) {}
    wakeRecognition = null;
  }
}

function reprendreWakeApresParole() {
  if (!wakeWatchEnabled || isListening || isSpeaking) return;
  majEtatWakeUI("standby", "En attente du mot « ANTHA »...");
  wakeRestartTimer = setTimeout(() => {
    if (wakeWatchEnabled && !isListening && !isSpeaking) {
      demarrerCycleWake();
    }
  }, 350);
}

function parlerTacheAutorisee(texte, permissionRequise = null) {
  if (sonCoupeManuel) return;
  if (!aPermission("accessibilite")) return;
  if (permissionRequise && !aPermission(permissionRequise)) return;
  if (!("speechSynthesis" in window) || !texte) return;

  const textePropre = String(texte)
    .replace(/```[\s\S]*?```/g, " bloc de code ")
    .replace(/[*_`#~>-]+/g, " ")
    .replace(/\s+/g, " ")
    .trim();
  if (!textePropre) return;

  const cfgLangue = obtenirConfigLangue();
  const voixCible = choisirVoixPourLangue(cfgLangue.speechLang);
  if (!voixCible && ["ln", "kg", "lua"].includes(cfgLangue.code)) {
    return;
  }

  try {
    isSpeaking = true;
    majUIControleSon("Lecture vocale : en cours...");
    mettreEnPauseWakePourParole();
    window.speechSynthesis.cancel();

    const utterance = new SpeechSynthesisUtterance(textePropre);
    utterance.lang = voixCible?.lang || cfgLangue.speechLang || "fr-FR";
    utterance.rate = 1.02;
    utterance.pitch = 1.04;
    if (voixCible) utterance.voice = voixCible;

    utterance.onend = () => {
      isSpeaking = false;
      majUIControleSon();
      reprendreWakeApresParole();
    };
    utterance.onerror = () => {
      isSpeaking = false;
      majUIControleSon();
      reprendreWakeApresParole();
    };

    window.speechSynthesis.speak(utterance);
  } catch (e) {
    isSpeaking = false;
    majUIControleSon();
    reprendreWakeApresParole();
  }
}

function jouerAccueilVocal() {
  if (voixAccueilJouee) return;
  voixAccueilJouee = true;
  initialiserBulleAccueilChat();
  parlerTacheAutorisee(construireAccueilPersonnalise());
}

function afficherPermissions() {
  const container = document.getElementById("permissionsList");
  if (!container) return;

  container.innerHTML = CATALOGUE_PERMISSIONS.map(p => {
    const accorde = aPermission(p.id);
    return `
      <div class="perm-item">
        <div class="perm-info">
          <div class="perm-title">${echapperHtml(p.titre)}</div>
          <div class="perm-desc">${echapperHtml(p.description)}</div>
        </div>
        <button
          type="button"
          class="perm-toggle ${accorde ? "granted" : "denied"}"
          onclick="basculerPermission('${p.id}')"
        >
          ${accorde ? "Autorisé" : "Refusé"}
        </button>
      </div>
    `;
  }).join("");
}

function basculerPermission(permId) {
  if (permId === "microphone") {
    permissionsActuelles.microphone = true;
    sauvegarderPermissions();
    reinitialiserAlerteMicro();
    afficherPermissions();
    return;
  }

  permissionsActuelles[permId] = !aPermission(permId);
  sauvegarderPermissions();
  afficherPermissions();

  if (permId === "accessibilite") {
    if (!aPermission("accessibilite")) {
      couperSonImmediatement();
    } else if (!sonCoupeManuel) {
      parlerTacheAutorisee("Mode lecture vocale activé.");
    }
  }
}

function definirToutesPermissions(autoriser) {
  CATALOGUE_PERMISSIONS.forEach(p => {
    permissionsActuelles[p.id] = p.id === "microphone" ? true : Boolean(autoriser);
  });
  sauvegarderPermissions();
  afficherPermissions();
  reinitialiserAlerteMicro();
}

function majEtatWakeUI(etat, texte) {
  const bar = document.getElementById("wakeBar");
  const label = document.getElementById("wakeStatusText");
  const btn = document.getElementById("wakeBtn");
  if (!bar && !label && !btn) return;

  if (bar) bar.classList.remove("standby", "armed");
  if (btn) btn.classList.remove("active");

  if (etat === "armed") {
    if (bar) bar.classList.add("armed");
    if (btn) {
      btn.classList.add("active");
      btn.textContent = "Arrêter";
    }
  } else if (etat === "standby") {
    if (bar) bar.classList.add("standby");
    if (btn) {
      btn.classList.add("active");
      btn.textContent = "Désactiver";
    }
  } else if (btn) {
    btn.textContent = "Activer « ANTHA »";
  }
  if (label) label.textContent = texte;
}

function arreterEcouteAntha() {
  wakeWatchEnabled = false;
  mettreEnPauseWakePourParole();
  majEtatWakeUI("off", "Écoute « ANTHA » : désactivée");
}

function contientMotCleAntha(texteNormalise) {
  const propre = String(texteNormalise || "").trim().toLowerCase();
  if (!propre) return false;

  const motifDirect = compilerMotif(VARIANTES_WAKE_DIRECTES);
  if (new RegExp(`\\b(?:${motifDirect})\\b`, "i").test(propre)) {
    return true;
  }

  if (!VARIANTES_WAKE_AMBIGUES.length) return false;

  const motifAmbigu = compilerMotif(VARIANTES_WAKE_AMBIGUES);
  const regexDebutAvecSuite = new RegExp(
    `^(?:hé|hey|dis|salut|bonjour|ok|okay|alors)?\\s*,?\\s*(?:${motifAmbigu})\\b\\s*[,:;-]+\\s*(.+)$`,
    "i"
  );
  return regexDebutAvecSuite.test(propre);
}

function extraireCommandeApresMotCle(texte) {
  const tousLesMotifs = compilerMotif([
    ...VARIANTES_WAKE_DIRECTES,
    ...VARIANTES_WAKE_AMBIGUES
  ]);
  const regex = new RegExp(
    `^(?:hé|hey|dis|salut|bonjour|ok|okay|alors)?\\s*,?\\s*(?:${tousLesMotifs})\\b\\s*[,:;-]?\\s*`,
    "i"
  );
  return String(texte || "").replace(regex, "").trim();
}

function demarrerCycleWake() {
  if (!wakeWatchEnabled || isListening || isSpeaking) return;

  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SpeechRecognition) {
    arreterEcouteAntha();
    signalerErreurMicroUnique(
      "no_speech_api",
      "Écoute continue indisponible sur ce navigateur : tu peux écrire ta commande ou utiliser le micro.",
      ""
    );
    return;
  }

  let declencheSurCeCycle = false;

  try {
    const rec = new SpeechRecognition();
    rec.lang = obtenirConfigLangue().recognitionLang || "fr-FR";
    rec.interimResults = true;
    rec.continuous = false;
    wakeRecognition = rec;

    rec.onresult = (event) => {
      if (declencheSurCeCycle) return;
      reinitialiserAlerteMicro();

      let transcript = "";
      let estFinal = false;
      for (let i = event.resultIndex; i < event.results.length; i++) {
        transcript += " " + (event.results[i]?.[0]?.transcript || "");
        if (event.results[i]?.isFinal) estFinal = true;
      }
      transcript = transcript.trim();
      if (!transcript) return;

      const normalise = transcript.toLowerCase();
      if (contientMotCleAntha(normalise)) {
        const commandeExtraite = extraireCommandeApresMotCle(transcript);
        if (!estFinal && !commandeExtraite) {
          return;
        }

        declencheSurCeCycle = true;
        majEtatWakeUI("armed", "Mot « ANTHA » détecté !");

        try {
          rec.onend = null;
          rec.stop();
        } catch (e) {}
        wakeRecognition = null;

        if (commandeExtraite.length > 1) {
          const msgInput = document.getElementById("msgInput");
          if (msgInput) msgInput.value = commandeExtraite;
          envoyerMessage(commandeExtraite);
        } else {
          ajouterMessage("antha", `Je t'écoute ${obtenirNomUtilisateur()}, dis-moi ce que tu veux.`, "");
          parlerTacheAutorisee("Je t'écoute.");
          wakeRestartTimer = setTimeout(() => {
            if (wakeWatchEnabled && !isListening && !isSpeaking) toggleDictee();
          }, 350);
        }
      }
    };

    rec.onerror = (err) => {
      const code = err?.error || "unknown";
      if (code === "no-speech" || code === "aborted") {
        if (wakeWatchEnabled && !isSpeaking) {
          majEtatWakeUI("standby", "En attente du mot « ANTHA »...");
        }
        return;
      }

      arreterEcouteAntha();
      if (code === "not-allowed" || code === "service-not-allowed") {
        signalerErreurMicroUnique(
          "wake_not_allowed",
          "Écoute « ANTHA » interrompue : le navigateur a bloqué le micro pour l'écoute continue. Vérifie l'icône à gauche de l'adresse ou utilise la saisie.",
          ""
        );
      } else if (code === "audio-capture") {
        signalerErreurMicroUnique(
          "wake_audio_capture",
          "Aucun microphone détecté pour l'écoute « ANTHA ». Vérifie ton entrée audio ou écris ta commande.",
          ""
        );
      } else {
        signalerErreurMicroUnique(
          `wake_${code}`,
          `Impossible de maintenir l'écoute « ANTHA » (${code}). Tu peux réessayer ou saisir ta commande.`,
          ""
        );
      }
    };

    rec.onend = () => {
      wakeRecognition = null;
      if (wakeWatchEnabled && !isListening && !isSpeaking) {
        majEtatWakeUI("standby", "En attente du mot « ANTHA »...");
        wakeRestartTimer = setTimeout(() => {
          if (wakeWatchEnabled && !isListening && !isSpeaking) demarrerCycleWake();
        }, 350);
      }
    };

    rec.start();
  } catch (innerErr) {
    arreterEcouteAntha();
    signalerErreurMicroUnique(
      "wake_start_fail",
      "Erreur au démarrage de l'écoute « ANTHA ». Vérifie l'autorisation micro du navigateur ou saisis ta commande.",
      ""
    );
  }
}

function toggleWakeWatch() {
  if (!wakeWatchEnabled) {
    wakeWatchEnabled = true;
    majEtatWakeUI("standby", "En attente du mot « ANTHA »...");
    demarrerCycleWake();
  } else {
    arreterEcouteAntha();
  }
}

function detecterCommandeWindowsLocale(texte) {
  const t = (texte || "").trim();
  const tLower = t.toLowerCase();

  const matchRapport = t.match(
    /\b(?:génère|genere|créer|creer|crée|fais)\s+(?:un\s+)?rapport(?:\s+(csv|txt|texte))?(?:\s+(?:sur|intitulé|nommé|appelé)\s+(.+))?$/i
  );
  if (matchRapport) {
    const typeExplicite = (matchRapport[1] || "").toLowerCase();
    const formatRapport =
      typeExplicite === "csv" || /\bcsv\b|\btableur\b|\bcolonnes\b/i.test(tLower)
        ? "csv"
        : "txt";
    const titre = (matchRapport[2] || "Rapport ANTHA").replace(/[.,!?]+$/, "").trim();

    return {
      permission: "fichiers",
      payload: {
        action: "generer_rapport",
        format_rapport: formatRapport,
        titre,
        contenu: t
      }
    };
  }

  const matchTri = t.match(
    /\b(?:trie|trier|range|ranger|organise|organiser)\s+(?:le\s+|mon\s+|ce\s+)?dossier(?:\s+([a-z0-9_\-\sàéèêëàâîïôùûç/]+))?$/i
  );
  if (matchTri) {
    const brutCible = (matchTri[1] || "").replace(/[.,!?]+$/, "").trim();
    const dossierCible =
      !brutCible || /^(ici|espace|courant|actuel|antha)$/i.test(brutCible)
        ? ""
        : brutCible.replace(/\s+/g, "_");

    return {
      permission: "fichiers",
      payload: {
        action: "trier_dossier",
        dossier_cible: dossierCible
      }
    };
  }

  const matchApp = tLower.match(
    /\b(ouvre|ouvrir|lance|lancer|démarre|demarre)\s+(?:l['’]application\s+|le\s+logiciel\s+|mon\s+|ma\s+|le\s+|la\s+)?(word|winword|excel|navigateur|edge|chrome|explorateur|bloc-notes|notepad|calculatrice)\b/
  );
  if (matchApp) {
    return {
      permission: "windows_apps",
      payload: {
        action: "ouvrir_application",
        nom_app: matchApp[2]
      }
    };
  }

  const matchDossier = tLower.match(
    /\b(crée|creer|créer)\s+(?:un\s+)?(?:nouveau\s+)?dossier\s+(?:nommé\s+|appelé\s+|pour\s+)?([a-z0-9_\-\sàéèêëàâîïôùûç]+)$/i
  );
  if (matchDossier) {
    const nomNettoye = matchDossier[2]
      .trim()
      .replace(/[.,!?]+$/, "")
      .replace(/\s+/g, "_");
    if (nomNettoye) {
      return {
        permission: "fichiers",
        payload: {
          action: "creer_dossier",
          nom_dossier: nomNettoye
        }
      };
    }
  }

  return null;
}

function detecterActionRestreinte(texte) {
  const t = (texte || "").toLowerCase();
  if (/\b(appel|appelle|appeler|contact|contacts|message|sms|whatsapp|envoyer un message|écrire à)\b/.test(t)) {
    return "contacts_appels_messages";
  }
  if (/\b(écran|ecran|navigation|naviguer|musique|lecture|média|media|volume)\b/.test(t)) {
    return "ecran_media";
  }
  return null;
}

async function executerCommandeWindowsSiApplicable(texte) {
  const intent = detecterCommandeWindowsLocale(texte);
  if (!intent) return false;

  if (!aPermission(intent.permission)) {
    const msgRefus = "Action bloquée : l'accès correspondant est désactivé dans les permissions.";
    ajouterMessage("antha", msgRefus, "");
    parlerTacheAutorisee(msgRefus);
    return true;
  }

  try {
    const res = await fetchAvecTimeout(`${API_BASE}/api/windows/action`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(intent.payload)
    }, 8000);
    const data = await res.json();

    if (data.confirmation_requise) {
      ajouterCarteConfirmation(data.raison, texte);
      parlerTacheAutorisee("Confirmation requise avant d'exécuter cette action.");
      return true;
    }

    const detail = data.resultat?.detail || (data.ok ? "Action Windows exécutée." : (data.erreur || "Échec de l'action Windows."));
    ajouterMessage("antha", detail, "");
    if (data.ok) {
      parlerTacheAutorisee(detail, intent.permission);
    }
    return true;
  } catch (e) {
    const msgErr = `Impossible d'exécuter l'action Windows (${API_BASE}/api/windows/action injoignable). Vérifie que uvicorn tourne.`;
    ajouterMessage("antha", msgErr, "");
    parlerTacheAutorisee("Impossible de joindre le serveur Windows.");
    return true;
  }
}

function evaluerCalculSimpleHorsLigne(texte) {
  const propre = String(texte || "")
    .toLowerCase()
    .replace(/,/g, ".")
    .replace(/^(?:calcule|combien\s+font|combien\s+fait|quel\s+est\s+le\s+résultat\s+de)\s+/i, "")
    .replace(/\s+x\s+|\s+fois\s+/gi, "*")
    .replace(/\s*:\s*|\s+divisé\s+par\s+/gi, "/")
    .replace(/[?.!]+$/g, "")
    .trim();

  if (!/^[0-9+\-*/().\s]+$/.test(propre) || !/[+\-*/]/.test(propre)) {
    return null;
  }
  try {
    const resultat = Function(`"use strict"; return (${propre});`)();
    if (typeof resultat === "number" && Number.isFinite(resultat)) {
      return `${propre} = ${resultat}`;
    }
  } catch (e) {}
  return null;
}

function construireRepliSelonMode(texte, { nom, mode, cfgContexte, cfgLangue, historique = [] }) {
  const brut = String(texte || "").trim();
  const lower = brut.toLowerCase();
  const codeLangue = cfgLangue?.code || "fr";

  const calcul = evaluerCalculSimpleHorsLigne(brut);
  if (calcul) {
    return calcul;
  }

  const estSalutation = /^(salut|bonjour|bonsoir|coucou|yo|bro|mbote|habari|muoyo|hello|hi)\b/i.test(lower);
  const demandeEtat = /\b(comment\s+(?:ça\s+)?va|tu\s+vas\s+bien|salam|nini\s+sango|keba)\b/i.test(lower);

  if (mode === "connecte") {
    if (codeLangue === "en") {
      return `Sorry ${nom}, the online service didn't respond in time for "${brut}". Please check your connection or try again shortly.`;
    }
    return `Désolé ${nom}, le service connecté n'a pas répondu à temps pour « ${brut} ». Vérifie ta connexion ou réessaie dans un instant.`;
  }

  if (codeLangue === "ln") {
    if (estSalutation || demandeEtat) {
      return `Mbote ${nom} ! Nazali malamu mingi. Tolobela nini lelo mpo na koluka mayele mpe kopanza makanisi na yo ?`;
    }
    return `Nayoki yo ${nom}. Osengi : « ${brut} ». Tokoki kokoba koluka mayele mpe kopanza makanisi na yo awa.`;
  }

  if (codeLangue === "kg") {
    if (estSalutation || demandeEtat) {
      return `Mbote ${nom} ! Mono kele mbote. Inki beto lenda tubila bubu yayi ?`;
    }
    return `Mono me wa nge ${nom}. Nge me tuba : « ${brut} ». Beto lenda landa masolo mpe bangindu na beto awa.`;
  }

  if (codeLangue === "sw") {
    if (estSalutation || demandeEtat) {
      return `Habari ${nom}! Niko tayari kusaidia. Tujadiliane nini leo?`;
    }
    return `Nimekupata ${nom}. Umesema: « ${brut} ». Tunaweza kuendelea kuchambua na kuelewa mada hii pamoja.`;
  }

  if (codeLangue === "lua") {
    if (estSalutation || demandeEtat) {
      return `Muoyo ${nom}! Ndi bimpe. Tudi tuyikila bua tshinyi lelu?`;
    }
    return `Ndi mukuteleje ${nom}. Udi wamba ne : « ${brut} ». Tudi mua kuenza malongolola ne ngenyi awa.`;
  }

  if (codeLangue === "en") {
    if (estSalutation || demandeEtat) {
      return `Hi ${nom}! What topic would you like to explore or study today?`;
    }
    return `Got it, ${nom}. Regarding "${brut}": we can break down the key points and structure your research here.`;
  }

  if (estSalutation || demandeEtat) {
    return `Salut ${nom} ! De quoi veux-tu discuter, faire des recherches ou approfondir tes connaissances aujourd'hui ?`;
  }

  const contexteNote = cfgContexte ? ` (${cfgContexte.label})` : "";
  const nbTours = Array.isArray(historique) ? historique.length : 0;
  const repere = nbTours > 0 ? " Nous gardons le fil de cette discussion." : "";

  return (
    `${nom}, au sujet de « ${brut} »${contexteNote} : le moteur local prend un peu plus de temps que prévu.${repere} ` +
    `Nous pouvons clarifier les points clés, poser les bonnes questions d'analyse et structurer l'approfondissement de ce sujet.`
  );
}

function genererReponseHorsLigne(texte, { nom, cfgContexte, cfgLangue, historique = [] }) {
  return construireRepliSelonMode(texte, {
    nom,
    mode: "hors_ligne",
    cfgContexte,
    cfgLangue,
    historique
  });
}

function lancerSplash3D() {
  const splash = document.getElementById("antha-splash");
  const barFill = document.getElementById("splash-bar-fill");
  const percentText = document.getElementById("splash-percent");
  const statusText = document.getElementById("splash-status-text");
  const logoCard = document.getElementById("splashLogoCard");

  if (!splash) return;

  const handleTilt = (clientX, clientY) => {
    if (!logoCard) return;
    const xRatio = (clientX / window.innerWidth - 0.5) * 2;
    const yRatio = (clientY / window.innerHeight - 0.5) * 2;
    const rotY = (xRatio * 18).toFixed(1);
    const rotX = (-yRatio * 16).toFixed(1);
    logoCard.style.transform = `translateY(-4px) rotateX(${rotX}deg) rotateY(${rotY}deg)`;
  };

  const onMouseMove = (e) => handleTilt(e.clientX, e.clientY);
  const onTouchMove = (e) => {
    if (e.touches && e.touches[0]) {
      handleTilt(e.touches[0].clientX, e.touches[0].clientY);
    }
  };

  window.addEventListener("mousemove", onMouseMove);
  window.addEventListener("touchmove", onTouchMove, { passive: true });

  const etapes = [
    { pct: 25, label: "Initialisation de l'univers ANTHA..." },
    { pct: 55, label: "IA créée par Nazareth SK" },
    { pct: 85, label: "Préparation de l'espace intelligent..." },
    { pct: 100, label: "Bienvenue" }
  ];

  let index = 0;
  const timer = setInterval(() => {
    if (index < etapes.length) {
      const etape = etapes[index];
      if (barFill) barFill.style.width = etape.pct + "%";
      if (percentText) percentText.textContent = etape.pct + "%";
      if (statusText) statusText.textContent = etape.label;
      index++;
    } else {
      clearInterval(timer);
      setTimeout(() => {
        splash.classList.add("splash-hidden");
        window.removeEventListener("mousemove", onMouseMove);
        window.removeEventListener("touchmove", onTouchMove);
        jouerAccueilVocal();
      }, 350);
    }
  }, 550);
}

function majBoutonAutomatisation() {
  const btn = document.getElementById("autoToggleBtn");
  if (!btn) return;
  btn.textContent = `Automatisation : ${automatisationActive ? "ACTIVÉE" : "DÉSACTIVÉE"}`;
}

function switchView(viewName) {
  if (viewName === "admin" && !estUtilisateurAdmin()) {
    viewName = "chat";
  }

  document.querySelectorAll(".view-container").forEach(v => v.classList.remove("active"));
  document.querySelectorAll(".nav-btn").forEach(b => b.classList.remove("active"));

  const viewEl = document.getElementById(`view-${viewName}`);
  const navEl = document.getElementById(`nav-${viewName}`);
  if (viewEl) viewEl.classList.add("active");
  if (navEl) navEl.classList.add("active");

  if (viewName !== "chat") {
    toggleTiroirActions(false);
    fermerRectoVerso();
  }

  if (viewName === "discussions") {
    chargerMemoire();
  } else if (viewName === "acces") {
    afficherPermissions();
  } else if (viewName === "univers") {
    majUIContexteUnivers();
  } else if (viewName === "admin") {
    chargerDashboardAdmin();
  }
}

async function setMode(mode, persister = false) {
  modeActuel = mode;
  document.getElementById("btnConnecte")?.classList.toggle("active", mode === "connecte");
  document.getElementById("btnHorsLigne")?.classList.toggle("active", mode === "hors_ligne");

  if (persister) {
    try {
      await fetchAvecTimeout(`${API_BASE}/api/utilisateur/${obtenirUtilisateurCourantId()}/preferences`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ mode_prefere: mode })
      }, 2000);
    } catch (e) {}
    const libelleMode = mode === "connecte" ? "Connecté" : "Hors ligne";
    const msgMode = mode === "hors_ligne"
      ? "Mode hors ligne activé : je te réponds via le moteur local et garde la main même sans internet."
      : `Mode basculé sur : ${libelleMode}`;
    ajouterMessage("antha", msgMode, "");
    parlerTacheAutorisee(msgMode);
  }
}

async function basculerAutomatisation() {
  const nouvelEtat = !automatisationActive;
  try {
    const res = await fetch(`${API_BASE}/api/utilisateur/${obtenirUtilisateurCourantId()}/preferences`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ automatisation_active: nouvelEtat })
    });
    if (res.ok) {
      const data = await res.json();
      automatisationActive = Boolean(data.utilisateur?.automatisation_active);
      majBoutonAutomatisation();
      parlerTacheAutorisee(`Automatisation ${automatisationActive ? "activée" : "désactivée"}.`);
    }
  } catch (e) {
    alert("Erreur lors de la mise à jour de l'automatisation.");
  }
}

function ajouterMessage(auteur, texte, metaText = "", enregistrer = true) {
  const chat = document.getElementById("chatArea");
  if (!chat) return;
  const div = document.createElement("div");
  div.className = `msg ${auteur}`;
  div.innerHTML = `${echapperHtml(texte)}${metaText ? `<div class="meta">${echapperHtml(metaText)}</div>` : ""}`;
  chat.appendChild(div);
  chat.scrollTop = chat.scrollHeight;

  if (enregistrer && (auteur === "user" || auteur === "antha")) {
    enregistrerDansConversationActive(auteur, texte, "");
  }
  return div;
}

function ajouterIndicateurReflexion() {
  retirerIndicateurReflexion();
  const chat = document.getElementById("chatArea");
  if (!chat) return null;

  const t = obtenirTextesUI(langueAntha);
  const div = document.createElement("div");
  div.className = "msg antha thinking-msg";
  div.dataset.thinking = "1";
  div.innerHTML = `<span class="thinking-dots">${echapperHtml(t.reflechit || "ANTHA réfléchit...")}</span>`;
  chat.appendChild(div);
  chat.scrollTop = chat.scrollHeight;
  indicateurReflexionEl = div;
  return div;
}

function retirerIndicateurReflexion() {
  if (indicateurReflexionEl && indicateurReflexionEl.parentNode) {
    indicateurReflexionEl.parentNode.removeChild(indicateurReflexionEl);
  }
  indicateurReflexionEl = null;
  const chat = document.getElementById("chatArea");
  if (chat) {
    chat.querySelectorAll('[data-thinking="1"]').forEach(el => el.remove());
  }
}

function ajouterCarteConfirmation(texteAlerte, objectifLie) {
  const chat = document.getElementById("chatArea");
  if (!chat) return;
  const div = document.createElement("div");
  div.className = "msg confirm-box";
  const safeGoal = echapperHtml(objectifLie).replace(/'/g, "\\'");
  div.innerHTML = `
    <div><strong>Confirmation requise</strong></div>
    <div style="margin-top:4px; font-size:12.5px;">${echapperHtml(texteAlerte)}</div>
    <div class="confirm-actions">
      <button type="button" class="btn-sm btn-approve" onclick="planifierEtExecuter('${safeGoal}', this.parentElement.parentElement)">
        Valider le plan
      </button>
      <button type="button" class="btn-sm btn-cancel" onclick="this.parentElement.parentElement.remove(); ajouterMessage('antha', 'Action annulée.', '');">
        Annuler
      </button>
    </div>
  `;
  chat.appendChild(div);
  chat.scrollTop = chat.scrollHeight;
}

async function verifierSanteEtProfil() {
  const badge = document.getElementById("apiStatus");
  const offerEl = document.getElementById("userOffer");
  try {
    const res = await fetchAvecTimeout(`${API_BASE}/api/sante`, {}, 2500);
    const data = await res.json();
    if (badge) badge.textContent = data.base_donnees_ok ? "API + DB OK" : "DB à vérifier";
  } catch (e) {
    if (badge) badge.textContent = "API hors ligne";
  }

  try {
    const userId = obtenirUtilisateurCourantId();
    const uRes = await fetchAvecTimeout(`${API_BASE}/api/utilisateur/${userId}`, {}, 2500);
    if (uRes.ok) {
      const uData = await uRes.json();
      const u = uData.utilisateur;
      if (u?.offre_code && offerEl) {
        offerEl.textContent = `OFFRE ${u.offre_code}`;
      }
      if (u?.mode_prefere === "hors_ligne" || u?.mode_prefere === "connecte") {
        await setMode(u.mode_prefere, false);
      }
      automatisationActive = Boolean(u?.automatisation_active);
      majBoutonAutomatisation();
    }
  } catch (e) {}
}

function extraireFragmentStreaming(ligneOuMorceau) {
  const propre = String(ligneOuMorceau || "").trim();
  if (!propre) return "";

  const sansDataPrefix = propre.startsWith("data:") ? propre.slice(5).trim() : propre;
  if (!sansDataPrefix || sansDataPrefix === "[DONE]") return "";

  if (sansDataPrefix.startsWith("{")) {
    try {
      const obj = JSON.parse(sansDataPrefix);
      if (typeof obj.token === "string") return obj.token;
      if (typeof obj.delta === "string") return obj.delta;
      if (typeof obj.reponse === "string") return obj.reponse;
      if (typeof obj.response === "string") return obj.response;
      if (obj.message && typeof obj.message.content === "string") return obj.message.content;
      return "";
    } catch (e) {
      return "";
    }
  }

  return ligneOuMorceau;
}

function estPresDuBas(conteneur, seuilPx = 80) {
  if (!conteneur) return true;
  return conteneur.scrollHeight - conteneur.clientHeight - conteneur.scrollTop <= seuilPx;
}

async function consommerFluxStreaming(res, bulleCible) {
  const contentType = (res.headers.get("content-type") || "").toLowerCase();
  const estFluxTexteOuEvenement =
    contentType.includes("text/event-stream") ||
    contentType.includes("application/x-ndjson") ||
    contentType.includes("text/plain");

  if (!res.body || !estFluxTexteOuEvenement) {
    const data = await res.json();
    const texte =
      typeof data.reponse === "string"
        ? data.reponse
        : (typeof data.response === "string" ? data.response : "Pas de réponse.");
    return {
      texteFinal: texte,
      metaData: data
    };
  }

  const reader = res.body.getReader();
  const decoder = new TextDecoder("utf-8");
  const chat = document.getElementById("chatArea");
  let tampon = "";
  let texteAccumule = "";
  let modeJsonLigne = false;
  let rafId = null;

  const planifierAffichage = () => {
    if (rafId !== null) return;
    rafId = requestAnimationFrame(() => {
      rafId = null;
      if (bulleCible && texteAccumule) {
        const doitScroller = estPresDuBas(chat);
        bulleCible.textContent = texteAccumule;
        if (doitScroller && chat) {
          chat.scrollTop = chat.scrollHeight;
        }
      }
    });
  };

  try {
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      const morceau = decoder.decode(value, { stream: true });
      tampon += morceau;

      const lignes = tampon.split(/\r?\n/);
      tampon = lignes.pop() || "";

      for (const ligne of lignes) {
        const trimmed = ligne.trim();
        if (!trimmed) continue;
        if (trimmed.startsWith("{") || trimmed.startsWith("data:")) {
          modeJsonLigne = true;
          const fragment = extraireFragmentStreaming(trimmed);
          if (fragment) {
            texteAccumule += fragment;
          }
        } else if (!modeJsonLigne) {
          texteAccumule += `${ligne}\n`;
        }
      }

      planifierAffichage();
    }

    if (tampon.trim()) {
      if (tampon.trim().startsWith("{") || tampon.trim().startsWith("data:")) {
        const fragment = extraireFragmentStreaming(tampon.trim());
        if (fragment) texteAccumule += fragment;
      } else if (!modeJsonLigne) {
        texteAccumule += tampon;
      }
    }
  } finally {
    if (rafId !== null) {
      cancelAnimationFrame(rafId);
      rafId = null;
    }
  }

  const texteNettoye = texteAccumule.trim();
  if (!texteNettoye) {
    return { texteFinal: "Pas de réponse.", metaData: {} };
  }

  if (texteNettoye.startsWith("{") && texteNettoye.endsWith("}")) {
    try {
      const parsed = JSON.parse(texteNettoye);
      if (typeof parsed.reponse === "string") {
        return { texteFinal: parsed.reponse, metaData: parsed };
      }
    } catch (e) {}
  }

  return { texteFinal: texteNettoye, metaData: {} };
}

async function envoyerMessage(texteForce = null) {
  const input = document.getElementById("msgInput");
  const texte = (texteForce ?? input?.value ?? "").trim();
  if (!texte) return;
  if (!texteForce && input) input.value = "";
  toggleTiroirActions(false);

  const userId = obtenirUtilisateurCourantId();
  const nomUtilisateur = obtenirNomUtilisateur();
  const cfgContexte = contexteUniversActif ? CONTEXTES_UNIVERS[contexteUniversActif] : null;
  const cfgLangue = obtenirConfigLangue();
  ajouterMessage("user", texte, "");

  const alerteCritique = detecterContenuCritiquePourAdmin(texte);
  if (alerteCritique) {
    signalerMessageCritiqueAdmin(
      userId,
      sessionUtilisateur?.email || "",
      alerteCritique.categorie,
      alerteCritique.gravite,
      texte
    );
    ajouterMessage("antha", alerteCritique.reponsePrudence, "");
    parlerTacheAutorisee(alerteCritique.reponsePrudence);
    return;
  }

  const actionRestreinte = detecterActionRestreinte(texte);
  if (actionRestreinte && !aPermission(actionRestreinte)) {
    const msgRefus = "Action refusée : l'accès correspondant est désactivé dans les permissions.";
    ajouterMessage("antha", msgRefus, "");
    parlerTacheAutorisee(msgRefus);
    return;
  }

  const traiteParWindows = await executerCommandeWindowsSiApplicable(texte);
  if (traiteParWindows) return;

  const historiqueRecent = obtenirHistoriqueRecentConversation();

  const directives = [
    `[Interlocuteur : ${nomUtilisateur} — réponds de façon naturelle, claire, pédagogique et approfondie pour aider l'utilisateur à comprendre, faire des recherches et développer ses connaissances même en local, sans imposer un cours si la discussion est libre.]`
  ];
  if (cfgContexte) {
    directives.push(`${cfgContexte.prefixe} (À garder en arrière-plan pour enrichir la réponse sans forcer le sujet si la personne veut discuter librement.)`);
  }
  if (cfgLangue.directive) {
    directives.push(cfgLangue.directive);
  }
  const messageEnvoye = `${directives.join("\n")}\n${texte}`;

  const bulleReflexion = ajouterIndicateurReflexion();

  try {
    const res = await fetchAvecTimeout(`${API_BASE}/api/discuter`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "Accept": "application/x-ndjson, text/event-stream, application/json"
      },
      body: JSON.stringify({
        utilisateur_id: userId,
        message: messageEnvoye,
        mode: modeActuel,
        langue: cfgLangue.code,
        historique: historiqueRecent,
        stream: true
      })
    }, OLLAMA_FETCH_TIMEOUT_MS);

    if (!res.ok) {
      throw new Error(`HTTP ${res.status}`);
    }

    const { texteFinal, metaData } = await consommerFluxStreaming(res, bulleReflexion);
    const reponseFinale = texteFinal || "Pas de réponse.";

    if (bulleReflexion && bulleReflexion.parentNode) {
      bulleReflexion.dataset.thinking = "";
      bulleReflexion.classList.remove("thinking-msg");
      bulleReflexion.textContent = reponseFinale;
      indicateurReflexionEl = null;
      enregistrerDansConversationActive("antha", reponseFinale, "");
      const chat = document.getElementById("chatArea");
      if (chat && estPresDuBas(chat)) {
        chat.scrollTop = chat.scrollHeight;
      }
    } else {
      retirerIndicateurReflexion();
      ajouterMessage("antha", reponseFinale, "");
    }

    parlerTacheAutorisee(reponseFinale);

    if (metaData?.securite?.confirmation_requise) {
      ajouterCarteConfirmation(metaData.securite.raison, texte);
    }
  } catch (err) {
    retirerIndicateurReflexion();
    const reponseSecours = construireRepliSelonMode(texte, {
      nom: nomUtilisateur,
      mode: modeActuel,
      cfgContexte,
      cfgLangue,
      historique: historiqueRecent
    });
    ajouterMessage("antha", reponseSecours, "");
    parlerTacheAutorisee(reponseSecours);
  }
}

async function planifierEtExecuter(objectif, boxEl) {
  if (boxEl) boxEl.remove();
  try {
    const userId = obtenirUtilisateurCourantId();
    const res = await fetch(`${API_BASE}/api/planifier`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        utilisateur_id: userId,
        objectif,
        mode: modeActuel
      })
    });
    const data = await res.json();
    if (res.ok && data.tache_id) {
      await deciderTache(data.tache_id, true);
      ajouterMessage("antha", `Tâche #${data.tache_id} confirmée et exécutée.`, "");
      parlerTacheAutorisee(`Tâche ${data.tache_id} exécutée.`, "fichiers");
    }
  } catch (e) {
    ajouterMessage("antha", "Erreur lors de la validation de la tâche.", "");
  }
}

async function deciderTache(tacheId, approuver) {
  if (approuver && !aPermission("fichiers")) {
    const msgRefus = "Exécution refusée : l'accès Fichiers & Espace de travail est désactivé.";
    ajouterMessage("antha", msgRefus, "");
    parlerTacheAutorisee(msgRefus);
    return;
  }

  try {
    await fetch(`${API_BASE}/api/taches/decision`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        tache_id: tacheId,
        utilisateur_id: obtenirUtilisateurCourantId(),
        approuver
      })
    });
  } catch (e) {
    alert("Erreur lors de la mise à jour de la tâche.");
  }
}

async function chargerMemoire() {
  afficherListeConversations();
  try {
    const userId = obtenirUtilisateurCourantId();
    const res = await fetch(`${API_BASE}/api/memoire/${userId}?limite=50`);
    if (res.ok) {
      const data = await res.json();
      const items = data?.souvenirs || data?.memoires || data?.messages || [];
      synchroniserAvecMemoireBackend(items);
      afficherListeConversations();
    }
  } catch (e) {}
}

async function viderMemoire() {
  const userId = obtenirUtilisateurCourantId();
  if (!confirm(`Effacer toutes les discussions et l'historique mémoire du compte #${userId} ?`)) return;
  try {
    sauvegarderConversations([]);
    sauvegarderConversationActiveId(null);
    requeteRechercheMemoire = "";
    const searchInput = document.getElementById("memorySearchInput");
    if (searchInput) searchInput.value = "";
    const clearBtn = document.getElementById("clearSearchBtn");
    if (clearBtn) clearBtn.style.display = "none";

    await fetch(`${API_BASE}/api/memoire/${userId}`, {
      method: "DELETE"
    }).catch(() => {});

    const chat = document.getElementById("chatArea");
    if (chat) {
      chat.innerHTML = `<div class="msg antha">${echapperHtml(construireAccueilPersonnalise())}</div>`;
    }
    afficherListeConversations([]);
    parlerTacheAutorisee("Mémoire effacée.");
  } catch (e) {
    alert("Erreur lors de l'effacement de la mémoire.");
  }
}

function toggleDictee() {
  try {
    permissionsActuelles.microphone = true;

    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      signalerErreurMicroUnique(
        "no_speech_api",
        "Reconnaissance vocale indisponible : écris ta commande ci-dessous et appuie sur Entrée.",
        ""
      );
      return;
    }

    const btn = document.getElementById("micBtn");
    if (isListening && recognition) {
      try { recognition.stop(); } catch (e) {}
      return;
    }

    mettreEnPauseWakePourParole();

    const rec = new SpeechRecognition();
    rec.lang = obtenirConfigLangue().recognitionLang || "fr-FR";
    rec.interimResults = false;
    recognition = rec;

    rec.onstart = () => {
      reinitialiserAlerteMicro();
      isListening = true;
      btn?.classList.add("listening");
      majEtatWakeUI("armed", "Écoute de ta commande en cours...");
    };

    rec.onresult = (event) => {
      reinitialiserAlerteMicro();
      const transcript = (event?.results?.[0]?.[0]?.transcript || "").trim();
      const msgInput = document.getElementById("msgInput");
      if (msgInput) msgInput.value = transcript;
      if (transcript) {
        envoyerMessage(transcript);
      }
    };

    rec.onerror = (err) => {
      const code = err?.error || "unknown";
      if (code === "no-speech" || code === "aborted") {
        return;
      }
      if (code === "not-allowed" || code === "service-not-allowed") {
        signalerErreurMicroUnique(
          "mic_not_allowed",
          "Micro bloqué par le navigateur : vérifie l'icône à gauche de l'adresse ou écris ta commande.",
          ""
        );
      } else {
        signalerErreurMicroUnique(
          `mic_${code}`,
          `Erreur micro (${code}). Tu peux réessayer ou saisir ta commande.`,
          ""
        );
      }
    };

    rec.onend = () => {
      isListening = false;
      recognition = null;
      btn?.classList.remove("listening");
      if (wakeWatchEnabled && !isSpeaking) {
        majEtatWakeUI("standby", "En attente du mot « ANTHA »...");
        wakeRestartTimer = setTimeout(() => {
          if (wakeWatchEnabled && !isListening && !isSpeaking) {
            demarrerCycleWake();
          }
        }, 350);
      } else if (!wakeWatchEnabled) {
        majEtatWakeUI("off", "Écoute « ANTHA » : désactivée");
      }
    };

    rec.start();
  } catch (e) {
    isListening = false;
    document.getElementById("micBtn")?.classList.remove("listening");
    signalerErreurMicroUnique(
      "mic_start_error",
      "Impossible de démarrer la dictée vocale ; tu peux écrire ta commande ci-dessous.",
      ""
    );
  }
}

function activerAutoMasquageScrollbar() {
  const conteneurs = document.querySelectorAll("#chatArea, .view-container, .auth-screen");
  const timers = new WeakMap();

  conteneurs.forEach(el => {
    const revelerTemporairement = () => {
      el.classList.add("is-scrolling");
      const ancienTimer = timers.get(el);
      if (ancienTimer) clearTimeout(ancienTimer);
      const nouveauTimer = setTimeout(() => {
        el.classList.remove("is-scrolling");
      }, 900);
      timers.set(el, nouveauTimer);
    };

    el.addEventListener("scroll", revelerTemporairement, { passive: true });
    el.addEventListener("pointerdown", revelerTemporairement, { passive: true });
  });
}

if ("speechSynthesis" in window && typeof window.speechSynthesis.addEventListener === "function") {
  window.speechSynthesis.addEventListener("voiceschanged", () => choisirVoixPourLangue(obtenirConfigLangue().speechLang));
}

window.addEventListener("beforeunload", () => {
  couperSonImmediatement();
  fermerRectoVerso();
});

document.addEventListener("click", () => {
  if (document.getElementById("antha-splash")?.classList.contains("splash-hidden")) {
    jouerAccueilVocal();
  }
}, { once: true });

appliquerEtatConnexionUI();
initialiserBulleAccueilChat();
majUILangueAntha();
appliquerLangueInterface();
majUIControleSon();
majUIContexteUnivers();
afficherPermissions();
activerAutoMasquageScrollbar();
lancerSplash3D();
verifierSanteEtProfil().catch(() => {});
if (estUtilisateurAdmin()) {
  chargerDashboardAdmin().catch(() => {});
}
// --- GESTION PWA & MESSAGE "SOUHAITEZ-VOUS INSTALLER L'APP ?" ---
let anthaDeferredInstallPrompt = null;

function estDejaInstallePwa() {
  const standaloneDisplay = window.matchMedia && window.matchMedia("(display-mode: standalone)").matches;
  const iosStandalone = window.navigator.standalone === true;
  return Boolean(standaloneDisplay || iosStandalone);
}

function estAppareilIos() {
  return /iphone|ipad|ipod/i.test(window.navigator.userAgent || "");
}

function afficherBanniereInstallationPwa(modeIos) {
  if (estDejaInstallePwa()) return;
  const banner = document.getElementById("pwaInstallBanner");
  const hint = document.getElementById("pwaInstallHint");
  const confirmBtn = document.getElementById("pwaInstallConfirmBtn");
  if (!banner) return;

  if (modeIos) {
    if (hint) {
      hint.textContent = "Sur iPhone : appuie sur Partager puis 'Sur l'écran d'accueil'.";
    }
    if (confirmBtn) {
      confirmBtn.textContent = "Compris";
    }
  } else {
    if (hint) {
      hint.textContent = "Ajouter ANTHA sur votre écran d'accueil.";
    }
    if (confirmBtn) {
      confirmBtn.textContent = "Installer";
    }
  }

  banner.style.display = "block";
}

function masquerBanniereInstallationPwa() {
  const banner = document.getElementById("pwaInstallBanner");
  if (banner) {
    banner.style.display = "none";
  }
}

window.addEventListener("beforeinstallprompt", (event) => {
  event.preventDefault();
  anthaDeferredInstallPrompt = event;
  afficherBanniereInstallationPwa(false);
});

window.addEventListener("appinstalled", () => {
  anthaDeferredInstallPrompt = null;
  masquerBanniereInstallationPwa();
});

document.addEventListener("DOMContentLoaded", () => {
  const confirmBtn = document.getElementById("pwaInstallConfirmBtn");
  const dismissBtn = document.getElementById("pwaInstallDismissBtn");

  if (confirmBtn) {
    confirmBtn.addEventListener("click", async () => {
      if (anthaDeferredInstallPrompt) {
        anthaDeferredInstallPrompt.prompt();
        await anthaDeferredInstallPrompt.userChoice;
        anthaDeferredInstallPrompt = null;
        masquerBanniereInstallationPwa();
      } else {
        masquerBanniereInstallationPwa();
      }
    });
  }

  if (dismissBtn) {
    dismissBtn.addEventListener("click", () => {
      masquerBanniereInstallationPwa();
    });
  }

  if (!estDejaInstallePwa() && estAppareilIos()) {
    afficherBanniereInstallationPwa(true);
  }

  if ("serviceWorker" in navigator) {
    navigator.serviceWorker.register("./sw.js").catch((err) => {
      console.error("Erreur enregistrement Service Worker :", err);
    });
  }
});

