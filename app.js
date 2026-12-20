const ICONS = {
  upload: '<path d="M12 16V4"/><path d="m7 9 5-5 5 5"/><path d="M4 16v3a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-3"/>',
  book: '<path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v16H6.5A2.5 2.5 0 0 0 4 21.5z"/><path d="M4 5.5v16"/><path d="M8 7h8"/>',
  history: '<path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5"/><path d="M12 7v5l3 2"/>',
  clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
  check: '<path d="m5 12 4 4L19 6"/>',
  lock: '<rect x="5" y="10" width="14" height="11" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/>',
  play: '<path d="m8 5 11 7-11 7z" fill="currentColor" stroke="none"/>',
  pause: '<rect x="7" y="5" width="3.5" height="14" rx="1" fill="currentColor" stroke="none"/><rect x="13.5" y="5" width="3.5" height="14" rx="1" fill="currentColor" stroke="none"/>',
  prev: '<path d="m15 6-6 6 6 6"/><path d="M6 6v12"/>',
  next: '<path d="m9 6 6 6-6 6"/><path d="M18 6v12"/>',
  repeat: '<path d="m17 2 4 4-4 4"/><path d="M3 11V9a3 3 0 0 1 3-3h15"/><path d="m7 22-4-4 4-4"/><path d="M21 13v2a3 3 0 0 1-3 3H3"/>',
  slow: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
  minus: '<path d="M5 12h14"/>',
  plus: '<path d="M12 5v14M5 12h14"/>',
  eyeOff: '<path d="m3 3 18 18"/><path d="M10.6 10.6a2 2 0 0 0 2.8 2.8"/><path d="M9.9 4.2A10.4 10.4 0 0 1 12 4c5.4 0 9.2 5 9.8 8a12.6 12.6 0 0 1-2.2 4"/><path d="M6.5 6.5C4.3 8 3 10.3 2.2 12c.6 3 4.4 8 9.8 8 1.2 0 2.4-.2 3.4-.6"/>',
  ear: '<path d="M6.5 9a5.5 5.5 0 1 1 11 0c0 3.5-3.5 4.2-3.5 7.5a3.5 3.5 0 0 1-7 0"/><path d="M10 9a2 2 0 1 1 4 0c0 1.6-2 2-2 4"/>',
  sparkle: '<path d="m12 3 1.5 4.5L18 9l-4.5 1.5L12 15l-1.5-4.5L6 9l4.5-1.5z"/><path d="m19 15 .7 2.3L22 18l-2.3.7L19 21l-.7-2.3L16 18l2.3-.7z"/>',
  arrowRight: '<path d="M5 12h14"/><path d="m13 6 6 6-6 6"/>',
  chevronRight: '<path d="m9 6 6 6-6 6"/>',
  x: '<path d="m6 6 12 12M18 6 6 18"/>',
  download: '<path d="M12 4v12"/><path d="m7 11 5 5 5-5"/><path d="M4 20h16"/>',
  refresh: '<path d="M20 7v5h-5"/><path d="M4 17v-5h5"/><path d="M6.1 9a7 7 0 0 1 11.5-2L20 12"/><path d="M17.9 15a7 7 0 0 1-11.5 2L4 12"/>',
  flag: '<path d="M5 21V4"/><path d="M5 5h11l-2 4 2 4H5"/>',
  link: '<path d="M10 13a5 5 0 0 0 7.1 0l2-2a5 5 0 0 0-7.1-7.1l-1.1 1.1"/><path d="M14 11a5 5 0 0 0-7.1 0l-2 2a5 5 0 0 0 7.1 7.1l1.1-1.1"/>',
  info: '<circle cx="12" cy="12" r="9"/><path d="M12 11v5"/><path d="M12 8h.01"/>',
  save: '<path d="M5 3h12l2 2v16H5z"/><path d="M8 3v6h8V3"/><path d="M8 21v-7h8v7"/>',
  target: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1" fill="currentColor"/>',
  volume: '<path d="M5 10v4h3l4 3V7l-4 3z"/><path d="M16 9a4 4 0 0 1 0 6"/><path d="M18.5 6.5a8 8 0 0 1 0 11"/>',
  headphones: '<path d="M4 14v-2a8 8 0 0 1 16 0v2"/><path d="M4 14h3v6H5a1 1 0 0 1-1-1z"/><path d="M20 14h-3v6h2a1 1 0 0 0 1-1z"/>',
  trash: '<path d="M4 7h16"/><path d="M9 7V4h6v3"/><path d="M7 7l1 13h8l1-13"/><path d="M10 11v5M14 11v5"/>',
  question: '<path d="M9.1 9a3 3 0 1 1 5.4 1.8c-1.4 1-2.5 1.7-2.5 3.2"/><path d="M12 17h.01"/>',
  edit: '<path d="M4 20h4l11-11-4-4L4 16z"/><path d="m13.5 6.5 4 4"/>',
  list: '<path d="M9 6h11M9 12h11M9 18h11"/><circle cx="4.5" cy="6" r="1"/><circle cx="4.5" cy="12" r="1"/><circle cx="4.5" cy="18" r="1"/>',
  headphones: '<path d="M4 14v-2a8 8 0 0 1 16 0v2"/><path d="M4 14h3v6H5a1 1 0 0 1-1-1z"/><path d="M20 14h-3v6h2a1 1 0 0 0 1-1z"/>',
  finish: '<path d="M20 6 9 17l-5-5"/>'
};

function icon(name, className = "") {
  return `<svg class="icon ${className}" viewBox="0 0 24 24" aria-hidden="true">${ICONS[name] || ICONS.info}</svg>`;
}

const STEPS = [
  { id: 1, label: "盲听做题" },
  { id: 2, label: "定位卡点" },
  { id: 3, label: "原文精听" },
  { id: 4, label: "循环跟读" },
  { id: 5, label: "遮原文复听" },
  { id: 6, label: "复盘卡" }
];

const DEMO_TIMINGS = [
  { start: 0.0, end: 4.915 },
  { start: 5.255, end: 8.85 },
  { start: 9.19, end: 19.2 },
  { start: 19.54, end: 27.835 },
  { start: 28.175, end: 36.34 },
  { start: 36.68, end: 41.46 }
];

const DEMO_SENTENCE_BASE = [
  {
    text: "Good morning, I'm looking for a quiet place to study this weekend.",
    ipa: "/ɡʊd ˈmɔːrnɪŋ, aɪm ˈlʊkɪŋ fər ə ˈkwaɪət pleɪs tə ˈstʌdi ðɪs ˈwiːkend./",
    syllables: ["Good", "mor·ning", "I'm", "loo·king", "for", "a", "qui·et", "place", "to", "stu·dy", "this", "week·end"],
    stress: ["mor·ning", "loo·king", "qui·et", "stu·dy", "week·end"],
    soundPoints: ["for 在自然语流中弱读为 /fər/，不要读成完整的 /fɔːr/。", "looking 的 /ɪŋ/ 与后面的 for 之间几乎没有停顿。", "this weekend 的重心落在 week 上，末尾 /d/ 轻收。"],
    contrast: {
      heard: "/lʊkɪŋ fɔːr ə ˈkwaɪət pleɪs/",
      actual: "/lʊkɪŋ fər ə ˈkwaɪət pleɪs/"
    },
    vocab: []
  },
  {
    text: "Have you tried the new reading room on the third floor?",
    ipa: "/hæv ju traɪd ðə nu ˈriːdɪŋ ruːm ɑn ðə θɜːrd flɔːr?/",
    syllables: ["Have", "you", "tried", "the", "new", "rea·ding", "room", "on", "the", "third", "floor"],
    stress: ["tried", "rea·ding", "third", "floor"],
    soundPoints: ["Have you 连读时 /v/ 与 /j/ 快速相接，听起来接近 /hævju/。", "room 的词尾 /m/ 直接滑向 on 的开头元音。", "third floor 中 /d/ 很轻，容易和 /f/ 黏在一起。"],
    contrast: {
      heard: "/ruːm ɑn ðə θɜːrd flɔːr/",
      actual: "/ruː·mɑn ðə θɜːr·flɔːr/"
    },
    vocab: []
  },
  {
    text: "Not yet. Actually, I've been putting off my term paper all week, so I'm going to stay in the library and finally get it done.",
    ipa: "/nɑt jɛt. ˈæktʃuəli, aɪv bɪn ˈpʊtɪŋ ɔf maɪ tɜːrm ˈpeɪpər ɔl wiːk, soʊ aɪm ˈɡoʊɪŋ tə steɪ ɪn ðə ˈlaɪbreri ænd ˈfaɪnəli ɡɛt ɪt dʌn./",
    syllables: ["Not", "yet", "Ac·tu·al·ly", "I've", "been", "put·ting", "off", "my", "term", "pa·per", "all", "week", "so", "I'm", "go·ing", "to", "stay", "in", "the", "li·bra·ry", "and", "fi·nal·ly", "get", "it", "done"],
    stress: ["Ac·tu·al·ly", "put·ting", "term", "pa·per", "li·bra·ry", "fi·nal·ly"],
    soundPoints: ["putting off 的 /ŋ/ 直接接到 /ɔ/，中间没有停顿。", "paper all 借助 /r/ 连读，听起来像 /ˈpeɪpərɔl/。", "going to 在口语里常压缩成 gonna /ˈɡɔnə/，不能逐词读。", "get it 中的 /t/ 变为轻弹音，听起来接近 /ɡeɾɪt/。"],
    contrast: {
      heard: "/ˈpeɪpər ɔl wiːk ... ɡet ɪt dʌn/",
      actual: "/ˈpeɪpə·rɔl wiːk ... ɡe·ɾɪt dʌn/"
    },
    vocab: [
      { word: "putting off", ipa: "/ˈpʊtɪŋ ɔf/", meaning: "phr. 推迟；拖延" },
      { word: "term paper", ipa: "/tɜːrm ˈpeɪpər/", meaning: "n. 学期论文" },
      { word: "get it done", ipa: "/ɡɛt ɪt dʌn/", meaning: "phr. 把它完成" }
    ]
  },
  {
    text: "That sounds smart. The new reading room is open until midnight, which gives us plenty of time after dinner.",
    ipa: "/ðæt saʊndz smɑːrt. ðə nu ˈriːdɪŋ ruːm ɪz ˈoʊpən ənˈtɪl ˈmɪdnaɪt, wɪtʃ ɡɪvz ʌs ˈplɛnti əv taɪm ˈæftər ˈdɪnər./",
    syllables: ["That", "sounds", "smart", "The", "new", "rea·ding", "room", "is", "o·pen", "un·til", "mid·night", "which", "gives", "us", "plen·ty", "of", "time", "af·ter", "din·ner"],
    stress: ["smart", "rea·ding", "o·pen", "mid·night", "plen·ty", "din·ner"],
    soundPoints: ["room is 中 /m/ 与 /ɪz/ 连读，听感接近 /ruːmɪz/。", "until 和 midnight 的重音分别在 /tɪl/ 与 /mɪd/，要抓住两个重拍。", "plenty of 弱化后接近 /ˈplɛntiəv/，of 的 /v/ 很轻。"],
    contrast: {
      heard: "/ˈriːdɪŋ ruːm ɪz ˈoʊpən/",
      actual: "/ˈriːdɪŋ ruː·mɪz ˈoʊpən/"
    },
    vocab: [
      { word: "midnight", ipa: "/ˈmɪdnaɪt/", meaning: "n. 午夜；子夜" },
      { word: "plenty of", ipa: "/ˈplɛnti əv/", meaning: "phr. 大量的；充足的" },
      { word: "after dinner", ipa: "/ˈæftər ˈdɪnər/", meaning: "phr. 晚饭后" }
    ]
  },
  {
    text: "Perfect. Why don't we book a room on the app first, and then grab something to eat before we head over?",
    ipa: "/ˈpɜːrfɪkt. waɪ doʊnt wi bʊk ə ruːm ɑn ði æp fɜːrst, ænd ðɛn ɡræb ˈsʌmθɪŋ tə it bɪˈfɔːr wi hɛd ˈoʊvər?/",
    syllables: ["Per·fect", "Why", "don't", "we", "book", "a", "room", "on", "the", "app", "first", "and", "then", "grab", "some·thing", "to", "eat", "be·fore", "we", "head", "o·ver"],
    stress: ["Per·fect", "book", "room", "first", "grab", "eat", "head"],
    soundPoints: ["book a 中 /k/ 直接接到 /ə/，听起来是一个连在一起的音节 /bʊkə/。", "room on 借助 /m/ 连读，/m/ 不要吞掉。", "head over 中 /d/ 与 /oʊ/ 连读，接近 /hɛdoʊvər/。"],
    contrast: {
      heard: "/bʊk ə ruːm ... hɛd ˈoʊvər/",
      actual: "/bʊ·kə ruːm ... hɛ·doʊvər/"
    },
    vocab: [
      { word: "book", ipa: "/bʊk/", meaning: "v. 预订；预约" },
      { word: "grab", ipa: "/ɡræb/", meaning: "v. 随便吃点；匆忙拿" },
      { word: "head over", ipa: "/hɛd ˈoʊvər/", meaning: "phr. 前往；动身去" }
    ]
  },
  {
    text: "Sounds like a plan. I'll meet you there at six.",
    ipa: "/saʊndz laɪk ə plæn. aɪl mit ju ðer ət sɪks./",
    syllables: ["Sounds", "like", "a", "plan", "I'll", "meet", "you", "there", "at", "six"],
    stress: ["Sounds", "plan", "meet", "six"],
    soundPoints: ["meet you 中 /t/ 与 /j/ 发生同化，听感接近 /miːtʃu/。", "there at 借助 /r/ 连读，接近 /ðerət/。", "at six 中 at 的 /t/ 很轻，重点落在 six 上。"],
    contrast: {
      heard: "/mit ju ðer æt sɪks/",
      actual: "/miː·tʃu ðe·rət sɪks/"
    },
    vocab: []
  }
];

const DEMO_SENTENCE_ANNOTATIONS = [
  [
    { id: "n1", after: "for", title: "for + a", type: "功能词弱读", desc: "for 的元音弱化为 /ər/，并与后面的 a 快速相连。", sound: "听起来像 /fərə/" }
  ],
  [
    { id: "n2", after: "room", title: "room + on", type: "辅音+元音连读", desc: "room 的词尾辅音 /m/ 接到 on 的开头元音 /ɑ/ 上。", sound: "/ruːm ɑn/ → /ruːmɑn/" },
    { id: "n3", after: "third", title: "third + floor", type: "爆破音失爆", desc: "third 末尾的 /d/ 只做很轻的口型，后面的 /f/ 紧接上来。", sound: "/θɜːr(d) flɔːr/" }
  ],
  [
    { id: "n4", after: "putting", title: "putting + off", type: "辅音+元音连读", desc: "词尾 /ŋ/ 与 off 的开头元音直接连接，中间没有停顿。", sound: "/ˈpʊtɪŋ ɔf/ → /ˈpʊtɪŋɔf/" },
    { id: "n5", after: "paper", title: "paper + all", type: "辅音+元音连读", desc: "美音里 paper 的末尾 /r/ 与 all 连读，形成 /rɔ/。", sound: "/ˈpeɪpər ɔl/ → /ˈpeɪpərɔl/" },
    { id: "n6", after: "going", title: "going to", type: "缩读与同化", desc: "going to 在口语里压缩成两个音节，常听成 gonna。", sound: "/ˈɡoʊɪŋ tə/ → /ˈɡɔnə/" },
    { id: "n7", after: "get", title: "get + it", type: "美音闪音", desc: "两个元音之间的 /t/ 轻弹成近似 /d/ 的音。", sound: "/ɡɛt ɪt/ → /ɡeɾɪt/" }
  ],
  [
    { id: "n8", after: "room", title: "room + is", type: "辅音+元音连读", desc: "room 的词尾 /m/ 与 is 的开头元音连在一起。", sound: "/ruːm ɪz/ → /ruːmɪz/" },
    { id: "n9", after: "plenty", title: "plenty + of", type: "元音+元音过渡", desc: "词尾 /i/ 向 of 的 /ə/ 滑动，of 的 /v/ 很轻。", sound: "/ˈplɛnti əv/ → /ˈplɛntiəv/" }
  ],
  [
    { id: "n10", after: "book", title: "book + a", type: "辅音+元音连读", desc: "book 的词尾 /k/ 与 a 连读，听起来像一个轻音节。", sound: "/bʊk ə/ → /bʊkə/" },
    { id: "n11", after: "room", title: "room + on", type: "辅音+元音连读", desc: "room 的词尾 /m/ 接到 on 上，不要丢掉 /m/。", sound: "/ruːm ɑn/ → /ruːmɑn/" },
    { id: "n12", after: "head", title: "head + over", type: "辅音+元音连读", desc: "head 的 /d/ 与 over 的开头元音连读。", sound: "/hɛd ˈoʊvər/ → /hɛdoʊvər/" }
  ],
  [
    { id: "n13", after: "meet", title: "meet + you", type: "缩读与同化", desc: "/t/ 遇到 /j/ 发生同化，听起来接近 /tʃ/。", sound: "/miːt ju/ → /miːtʃu/" },
    { id: "n14", after: "there", title: "there + at", type: "辅音+元音连读", desc: "there 的末尾 /r/ 与 at 连读，形成轻快的过渡。", sound: "/ðer æt/ → /ðerət/" }
  ]
];

const DEMO_QUESTIONS = [
  {
    id: "q1",
    type: "细节理解",
    stem: "What does the man plan to do this weekend?",
    options: [
      "Visit the city library with friends",
      "Buy a new bike before Monday",
      "Stay in the library and finish his term paper",
      "Join a volunteer program on campus"
    ],
    answer: 2,
    evidence: 2,
    explanation: "putting off my term paper 说明论文一直拖着没写；stay in the library 和 get it done 对应选项中的地点与行动。",
    replacements: [{ from: "finish his term paper", to: "get it done", kind: "词对词替换" }],
    signals: ["actually", "so"]
  },
  {
    id: "q2",
    type: "原因细节",
    stem: "Why does the woman recommend the new reading room?",
    options: [
      "It stays open until midnight",
      "It is next to the dining hall",
      "It has more comfortable seats",
      "It offers free coffee after dinner"
    ],
    answer: 0,
    evidence: 3,
    explanation: "open until midnight 直接对应“更长的开放时间”，after dinner 只说明时间充足，并不是推荐理由。",
    replacements: [{ from: "longer opening hours", to: "open until midnight", kind: "概括替换" }],
    signals: ["actually", "which", "until"]
  },
  {
    id: "q3",
    type: "行动推断",
    stem: "What will the speakers probably do next?",
    options: [
      "Reserve a study room online",
      "Ask the librarian for help",
      "Take a short break first",
      "Attend a group discussion"
    ],
    answer: 0,
    evidence: 4,
    explanation: "Why don't we... 提出建议，book a room on the app 就是先在网上预约自习室；吃饭和见面都在预约之后。",
    replacements: [{ from: "reserve a study room online", to: "book a room on the app", kind: "短语替换" }],
    signals: ["why don't we", "then", "before"]
  }
];

const DEMO_WORDS = [
  {
    id: "midnight",
    word: "midnight",
    ipa: "/ˈmɪdnaɪt/",
    meaning: "n. 午夜；子夜",
    sentenceIndex: 3,
    reason: "本套低频词 · 自动收录"
  },
  {
    id: "grab",
    word: "grab",
    ipa: "/ɡræb/",
    meaning: "v. 随便吃点；匆忙拿",
    sentenceIndex: 4,
    reason: "本套口语词 · 自动收录"
  },
  {
    id: "head over",
    word: "head over",
    ipa: "/hɛd ˈoʊvər/",
    meaning: "phr. 前往；动身去",
    sentenceIndex: 4,
    reason: "本套短语 · 自动收录"
  }
];

const audio = document.getElementById("audioEl");
const appEl = document.getElementById("app");
const stepperEl = document.getElementById("stepper");
const leftPanelEl = document.getElementById("leftPanel");
const centerStageEl = document.getElementById("centerStage");
const rightPanelEl = document.getElementById("rightPanel");
const sessionTitleEl = document.getElementById("sessionTitle");
const sessionClockEl = document.getElementById("sessionClock");
const modalRootEl = document.getElementById("modalRoot");
const toastEl = document.getElementById("toast");

const STORAGE_KEY = "tingdian_recaps_v1";
const WAVE_BAR_COUNT = 80;
const WAVE_HEIGHTS = Array.from({ length: WAVE_BAR_COUNT }, (_, i) => {
  const a = Math.abs(Math.sin(i * 0.63 + 0.8));
  const b = Math.abs(Math.sin(i * 0.19 + 1.7));
  return Math.round(16 + a * 40 + b * 16);
});

let state;
let toastTimer = null;
let slowRestoreSpeed = null;
let lastSentenceAt = -1;
let suppressClickAfterWave = false;
let materialsCatalog = [];
let papersCatalog = [];
let activePaper = null;
let libraryTab = "papers";
let libraryFilter = "all";
let backendOnline = false;
let processingPollTimer = null;
let baselinePromptChecked = false;
let assessmentAudio = null;
let assessmentPlayingGroup = null;

function cloneDemoSentences() {
  return DEMO_SENTENCE_BASE.map((base, index) => ({
    ...base,
    id: `S${String(index + 1).padStart(2, "0")}`,
    index,
    start: DEMO_TIMINGS[index].start,
    end: DEMO_TIMINGS[index].end,
    annotations: DEMO_SENTENCE_ANNOTATIONS[index].map((annotation, annotationIndex) => {
      const tokens = tokenizeText(base.text);
      const afterIndex = tokens.findIndex((token) => cleanWord(token) === annotation.after);
      return {
        ...annotation,
        uid: `S${index + 1}:${annotation.id}`,
        afterIndex: afterIndex >= 0 ? afterIndex : annotationIndex
      };
    })
  }));
}

function createInitialState() {
  return {
    material: "demo",
    materialId: "campus-service",
    mode: "practice",
    paperId: null,
    paperData: null,
    examAnswers: {},
    examStarted: false,
    examAudioFinished: false,
    examSubmitted: false,
    examCurrentGroup: 0,
    examGroupHeard: new Set(),
    examRemaining: null,
    examStartTime: null,
    processing: null,
    words: [],
    diagnoses: {},
    sentenceDiagnoses: {},
    profileData: null,
    assessment: null,
    title: "校园服务通知 · 校园对话",
    tag: "演示材料",
    audioSrc: "assets/demo-listening.wav",
    duration: 41.46,
    sentences: cloneDemoSentences(),
    questions: DEMO_QUESTIONS.map((question) => ({
      ...question,
      options: [...question.options],
      replacements: question.replacements.map((item) => ({ ...item })),
      signals: [...question.signals]
    })),
    wordbook: DEMO_WORDS.map((word) => ({ ...word })),
    step: 1,
    maxStep: 1,
    visited: new Set([1]),
    answers: {},
    checked: false,
    stuck: new Set(),
    currentSentence: 0,
    selectedAnnotation: null,
    disabledAnnotations: new Set(),
    annotationFeedback: new Set(),
    speed: 1,
    loop: false,
    playing: false,
    practice: {},
    trained: new Set(),
    listened: new Set(),
    abA: null,
    abB: null,
    startedAt: Date.now(),
    elapsed: 0,
    finishedAt: null,
    recapSaved: false
  };
}

function tokenizeText(text) {
  return text.match(/\S+/g) || [];
}

function cleanWord(token) {
  return token.toLowerCase().replace(/^[^a-z']+|[^a-z']+$/g, "");
}

function wordKey(word) {
  return word.trim().toLowerCase();
}

function getSentence(index = state.currentSentence) {
  return state.sentences[index] || state.sentences[0];
}

function getStuckIndices() {
  return [...state.stuck].sort((a, b) => a - b);
}

function getFocusIndices() {
  const stuck = getStuckIndices();
  if (stuck.length) return stuck;
  return [Math.max(0, Math.min(state.sentences.length - 1, state.currentSentence || 0))];
}

function isBackendMode() {
  return state.material === "library" || state.material === "upload";
}

function formatTime(seconds, compact = false) {
  const safe = Number.isFinite(seconds) ? Math.max(0, seconds) : 0;
  const mins = Math.floor(safe / 60);
  const secs = Math.floor(safe % 60);
  if (compact) return `${String(mins).padStart(2, "0")}:${String(secs).padStart(2, "0")}`;
  return `${mins}:${String(secs).padStart(2, "0")}`;
}

function formatDurationReadable(seconds) {
  const safe = Math.max(0, Math.floor(seconds));
  const mins = Math.floor(safe / 60);
  const secs = safe % 60;
  if (mins === 0) return `${secs} 秒`;
  return `${mins} 分 ${String(secs).padStart(2, "0")} 秒`;
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function showToast(message) {
  toastEl.textContent = message;
  toastEl.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toastEl.classList.remove("show"), 2400);
}

function trackEvent(type, payload = {}) {
  const body = {
    type,
    materialId: payload.materialId || state.materialId || state.paperId || null,
    paperId: payload.paperId || state.paperId || null,
    ...payload
  };
  if (!body.groupId && state.mode === "exam" && state.paperData) {
    body.groupId = state.paperData.groups[state.examCurrentGroup]?.id || null;
  }
  fetch("/api/events", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
    keepalive: true
  }).catch(() => {});
}

function questionDimension(question) {
  if (!question) return "detail";
  const type = String(question.type || question.question_type || "").toLowerCase();
  const stem = String(question.stem || "").toLowerCase();
  if (type.includes("数字") || type.includes("时间") || type.includes("频率") || /\b(how many|how much|how often|when|what time|percent)\b/.test(stem)) return "number";
  if (type.includes("主旨") || type.includes("话题") || type.includes("主题") || (type.includes("目的") && !type.includes("细节")) || /\b(mainly|main purpose|purpose of)\b/.test(stem)) return "main_idea";
  if (type.includes("推断") || type.includes("态度") || type.includes("建议") || type.includes("行动") || type.includes("观点")) return "inference";
  if (type.includes("词义") || type.includes("场景")) return "scene_vocab";
  return "detail";
}

function diagnosisKey(question, groupId = state.materialId) {
  return `${groupId}:${question.id || question.number}`;
}

async function requestDiagnosis({ groupId, materialId, paperId, question, selected, questionNumber }) {
  const key = diagnosisKey(question, groupId);
  state.diagnoses[key] = { status: "pending" };
  try {
    const response = await fetch("/api/diagnose", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        materialId: paperId || materialId || groupId,
        groupId,
        paperId,
        questionId: question.id,
        questionNumber,
        selected
      })
    });
    const diagnosis = await response.json();
    if (!response.ok) throw new Error(diagnosis.error || "诊断失败");
    state.diagnoses[key] = {
      status: "ready",
      ...diagnosis,
      contextMaterialId: paperId || materialId || groupId,
      contextGroupId: groupId,
      questionType: question.type || question.question_type || ""
    };
    trackEvent("diagnosis", {
      materialId: paperId || materialId || groupId,
      groupId,
      paperId,
      questionId: question.id,
      questionNumber,
      questionType: question.type || question.question_type || "",
      dimension: diagnosis.primary?.dimension,
      code: diagnosis.primary?.code,
      providerUsed: diagnosis.diagnosisMeta?.providerUsed ?? diagnosis.provider,
      fallback: diagnosis.diagnosisMeta?.fallback ?? false,
      correct: false,
      label: diagnosis.primary?.label,
      reason: diagnosis.primary?.reason
    });
  } catch (error) {
    state.diagnoses[key] = { status: "failed", error: error.message || "诊断失败" };
  }
  renderAll({ preserveScroll: true });
}

function recordDiagnosisFeedback(key, result) {
  const diagnosis = state.diagnoses?.[key];
  if (!diagnosis || diagnosis.status !== "ready" || diagnosis.feedback) return;
  if (!["accurate", "inaccurate", "unsure"].includes(result)) return;
  diagnosis.feedback = result;
  trackEvent("diagnosis_feedback", {
    materialId: diagnosis.contextMaterialId || diagnosis.materialId,
    groupId: diagnosis.contextGroupId || diagnosis.materialId,
    questionId: diagnosis.questionId,
    questionNumber: diagnosis.questionNumber,
    questionType: diagnosis.questionType,
    dimension: diagnosis.primary?.dimension,
    label: diagnosis.primary?.label,
    result
  });
  renderAll({ preserveScroll: true });
  setTimeout(refreshProfileBadge, 900);
  const labels = { accurate: "准确", inaccurate: "不准确", unsure: "不确定" };
  showToast(`已记录诊断反馈：${labels[result]}`);
}

function renderDiagnosisInline(question, groupId = state.materialId) {
  const diagnosis = state.diagnoses[diagnosisKey(question, groupId)];
  if (!diagnosis) return "";
  if (diagnosis.status === "pending") {
    return `<div class="diagnosis-inline pending"><span class="live-dot playing"></span><span>正在结合原文证据、选项分析与学习记录定位错因…</span></div>`;
  }
  if (diagnosis.status === "failed") {
    return `<div class="diagnosis-inline failed">错因诊断暂不可用：${escapeHtml(diagnosis.error)}</div>`;
  }
  const primary = diagnosis.primary || {};
  const evidence = diagnosis.evidence || {};
  const evidenceIndex = Number(evidence.sentenceIndex ?? question.evidence ?? 0);
  const strengthLabel = primary.evidenceLabel || { high: "证据强度：强", medium: "证据强度：中", low: "证据强度：弱" }[primary.evidenceStrength] || "证据强度：中";
  const key = diagnosisKey(question, groupId);
  const feedbackLabels = { accurate: "准确", inaccurate: "不准确", unsure: "不确定" };
  return `
    <div class="diagnosis-inline ready">
      <div class="diagnosis-head">
        <span>错因诊断 · ${escapeHtml(diagnosis.providerLabel || "本地规则引擎")}</span>
        <strong>${escapeHtml(primary.label || "错因待分析")}</strong>
        <em class="evidence-badge ${escapeHtml(primary.evidenceStrength || "medium")}">${escapeHtml(strengthLabel)}</em>
      </div>
      <p>${escapeHtml(primary.reason || diagnosis.summary || "")}</p>
      ${evidence.text ? `<blockquote><b>S${String(evidenceIndex + 1).padStart(2, "0")}</b>${escapeHtml(evidence.text)}</blockquote>` : ""}
      <div class="diagnosis-actions">
        <button class="micro-btn active" type="button" data-action="follow-diagnosis" data-step="3" data-sentence="${evidenceIndex}" data-group-id="${escapeHtml(groupId)}">${escapeHtml(diagnosis.nextSteps?.[0]?.label || "去原文拆解")}</button>
        <button class="micro-btn" type="button" data-action="follow-diagnosis" data-step="${diagnosis.nextSteps?.[1]?.step || 4}" data-sentence="${evidenceIndex}" data-group-id="${escapeHtml(groupId)}">${escapeHtml(diagnosis.nextSteps?.[1]?.label || "开始跟读")}</button>
      </div>
      <div class="diagnosis-feedback">
        <span>${diagnosis.feedback ? `已反馈：${feedbackLabels[diagnosis.feedback]}` : "这条诊断准确吗？"}</span>
        ${["accurate", "inaccurate", "unsure"].map((value) => `
          <button class="micro-btn ${diagnosis.feedback === value ? "active" : ""}" type="button"
            data-action="diagnosis-feedback" data-result="${value}" data-diagnosis-key="${escapeHtml(key)}"
            ${diagnosis.feedback ? "disabled" : ""}>${feedbackLabels[value]}</button>
        `).join("")}
      </div>
      ${diagnosis.providerNote ? `<small class="diagnosis-note">${escapeHtml(diagnosis.providerNote)}</small>` : ""}
    </div>
  `;
}

async function requestSentenceDiagnosis(sentenceIndex) {
  state.sentenceDiagnoses[sentenceIndex] = { status: "pending" };
  try {
    const response = await fetch("/api/diagnose/stuck", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        materialId: state.paperId || state.materialId,
        groupId: state.materialId,
        paperId: state.paperId || null,
        sentenceIndex
      })
    });
    const diagnosis = await response.json();
    if (!response.ok) throw new Error(diagnosis.error || "卡点诊断失败");
    state.sentenceDiagnoses[sentenceIndex] = { status: "ready", ...diagnosis };
    trackEvent("diagnosis", {
      materialId: state.paperId || state.materialId,
      groupId: state.materialId,
      paperId: state.paperId || null,
      sentenceIndex,
      sentenceText: getSentence(sentenceIndex).text,
      dimension: diagnosis.primary?.dimension,
      code: diagnosis.primary?.code,
      providerUsed: diagnosis.diagnosisMeta?.providerUsed ?? diagnosis.provider,
      fallback: diagnosis.diagnosisMeta?.fallback ?? false,
      label: diagnosis.primary?.label,
      reason: diagnosis.primary?.reason
    });
  } catch (error) {
    state.sentenceDiagnoses[sentenceIndex] = { status: "failed", error: error.message || "卡点诊断失败" };
  }
  renderAll({ preserveScroll: true });
}

function renderSentenceDiagnosis(index, groupId = state.materialId) {
  const diagnosis = state.sentenceDiagnoses[index];
  if (!diagnosis) return "";
  if (diagnosis.status === "pending") return '<div class="diagnosis-inline pending"><span class="live-dot playing"></span><span>正在结合音变标注与卡点记录定位原因…</span></div>';
  if (diagnosis.status === "failed") return `<div class="diagnosis-inline failed">卡点诊断暂不可用：${escapeHtml(diagnosis.error)}</div>`;
  const primary = diagnosis.primary || {};
  const strengthLabel = primary.evidenceLabel || { high: "证据强度：强", medium: "证据强度：中", low: "证据强度：弱" }[primary.evidenceStrength] || "证据强度：中";
  return `
    <div class="diagnosis-inline ready sentence-diagnosis">
      <div class="diagnosis-head"><span>卡点诊断 · ${escapeHtml(diagnosis.providerLabel || "本地规则引擎")}</span><strong>${escapeHtml(primary.label)}</strong><em class="evidence-badge ${escapeHtml(primary.evidenceStrength || "medium")}">${escapeHtml(strengthLabel)}</em></div>
      <p>${escapeHtml(primary.reason)}</p>
      <div class="diagnosis-actions">
        ${(diagnosis.nextSteps || []).map((step) => `
          <button class="micro-btn" type="button" data-action="follow-diagnosis" data-step="${step.step}" data-sentence="${index}" data-group-id="${escapeHtml(groupId)}">${escapeHtml(step.label)}</button>
        `).join("")}
      </div>
      ${diagnosis.providerNote ? `<small class="diagnosis-note">${escapeHtml(diagnosis.providerNote)}</small>` : ""}
    </div>
  `;
}

function questionCorrectCount() {
  return state.questions.filter((question) => state.answers[question.id] === question.answer).length;
}

function wordbookContains(word) {
  const key = wordKey(word);
  return state.wordbook.some((entry) => wordKey(entry.word) === key);
}

function hasHardWord(token) {
  const cleaned = cleanWord(token);
  if (!cleaned) return false;
  return state.wordbook.some((entry) => wordKey(entry.word) === cleaned && !entry.word.includes(" "));
}

function init() {
  ensureLearnerId();
  state = createInitialState();
  bindStaticUI();
  loadSessionAudio();
  renderAll({ resetScroll: true });
  startClock();
  requestAnimationFrame(audioLoop);
  refreshMaterialCatalog();
  refreshProfileBadge();
}

async function bootstrap() {
  try {
    const response = await fetch("/api/auth/status", { cache: "no-store" });
    if (response.ok) {
      const auth = await response.json();
      if (auth.required && !auth.authenticated) {
        renderAuthGate();
        return;
      }
    }
  } catch {
    // Offline fallback: let the existing local demo boot without a backend.
  }
  init();
}

function renderAuthGate() {
  modalRootEl.innerHTML = `
    <div class="modal-backdrop">
      <section class="modal-card auth-modal" role="dialog" aria-modal="true" aria-labelledby="authTitle">
        <div class="modal-header">
          <div>
            <h2 id="authTitle">输入访问口令</h2>
            <p>当前站点已开启访问保护。请输入部署时配置的访问口令，通过后才能加载学习材料与个人数据。</p>
          </div>
        </div>
        <div class="modal-body">
          <div class="field">
            <label for="authToken">访问口令</label>
            <input id="authToken" type="password" autocomplete="current-password" placeholder="请输入访问口令" />
          </div>
          <div id="authError" class="auth-error" role="alert"></div>
        </div>
        <div class="modal-footer">
          <button class="btn primary" id="authLoginBtn" type="button">${icon("lock", "sm")} 验证并进入</button>
        </div>
      </section>
    </div>
  `;
  const input = document.getElementById("authToken");
  const button = document.getElementById("authLoginBtn");
  input?.focus();
  const submit = () => submitAuthLogin(input?.value || "");
  button?.addEventListener("click", submit);
  input?.addEventListener("keydown", (event) => {
    if (event.key === "Enter") submit();
  });
}

async function submitAuthLogin(token) {
  const errorEl = document.getElementById("authError");
  if (!token.trim()) {
    if (errorEl) errorEl.textContent = "请输入访问口令";
    return;
  }
  try {
    const response = await fetch("/api/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ token: token.trim() })
    });
    const payload = await response.json();
    if (!response.ok || !payload.authenticated) throw new Error(payload.error || "访问口令不正确");
    modalRootEl.innerHTML = "";
    init();
  } catch (error) {
    if (errorEl) errorEl.textContent = error.message || "访问口令不正确";
  }
}

function ensureLearnerId() {
  try {
    let learnerId = localStorage.getItem("tingdian_learner_id");
    const requestedLearner = new URLSearchParams(globalThis.location?.search || "").get("learner");
    if (requestedLearner && /^[A-Za-z0-9_.-]{1,80}$/.test(requestedLearner)) {
      learnerId = requestedLearner;
      localStorage.setItem("tingdian_learner_id", learnerId);
    }
    if (!learnerId) {
      const random = globalThis.crypto?.randomUUID?.() || `${Date.now()}-${Math.random().toString(36).slice(2)}`;
      learnerId = `learner-${random}`;
      localStorage.setItem("tingdian_learner_id", learnerId);
    }
    document.cookie = `tingdian_learner=${encodeURIComponent(learnerId)}; Path=/; Max-Age=31536000; SameSite=Lax`;
    return learnerId;
  } catch {
    return "local";
  }
}

function bindStaticUI() {
  document.getElementById("importBtn").innerHTML = `${icon("headphones")}<span class="btn-label">听力材料</span>`;
  document.getElementById("wordbookBtn").innerHTML = `${icon("book")}<span class="btn-label">生词本</span><span class="badge-count" id="wordCountBadge">0</span>`;
  document.getElementById("historyBtn").innerHTML = `${icon("history")}<span class="btn-label">复盘记录</span>`;
  document.getElementById("profileBtn").innerHTML = `${icon("target")}<span class="btn-label">能力画像</span><span class="badge-count" id="dueReviewBadge">0</span>`;

  document.getElementById("importBtn").addEventListener("click", openMaterialLibraryModal);
  document.getElementById("wordbookBtn").addEventListener("click", openWordbookModal);
  document.getElementById("historyBtn").addEventListener("click", openHistoryModal);
  document.getElementById("profileBtn").addEventListener("click", openProfileModal);

  document.addEventListener("click", handleDocumentClick);
  document.addEventListener("pointerdown", handlePointerDown);
  document.addEventListener("pointerup", handlePointerUp);
  document.addEventListener("pointercancel", handlePointerUp);
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") closeModal();
    if (event.code === "Space" && !isTypingTarget(event.target) && modalRootEl.innerHTML === "") {
      event.preventDefault();
      togglePlay();
    }
  });

  audio.addEventListener("play", () => {
    state.playing = true;
    updatePlayButtonUI();
  });
  audio.addEventListener("pause", () => {
    state.playing = false;
    updatePlayButtonUI();
  });
  audio.addEventListener("loadedmetadata", () => {
    if (Number.isFinite(audio.duration) && audio.duration > 0.5) {
      state.duration = audio.duration;
    }
    renderAll({ preserveScroll: true });
  });
  audio.addEventListener("ended", () => {
    if (state.step === 1) {
      state.playing = false;
      updatePlayButtonUI();
    }
  });
}

function isTypingTarget(target) {
  if (!(target instanceof Element)) return false;
  const tag = target.tagName;
  return tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT" || target.isContentEditable;
}

function loadSessionAudio() {
  audio.pause();
  audio.removeAttribute("src");
  audio.preload = "auto";
  audio.src = state.audioSrc;
  audio.load();
  audio.playbackRate = state.speed;
  lastSentenceAt = -1;
}

function startClock() {
  setInterval(() => {
    if (!state) return;
    if (state.mode === "exam" && state.paperData) {
      if (state.examStarted && !state.examSubmitted && Number.isFinite(state.examRemaining)) {
        state.examRemaining = Math.max(0, state.examRemaining - 1);
        if (state.examRemaining === 0) submitExam(true);
      }
      updateSessionClockUI();
      return;
    }
    if (state.step === 6) return;
    state.elapsed = Math.floor((Date.now() - state.startedAt) / 1000);
    updateSessionClockUI();
  }, 1000);
}

function captureScrollState() {
  return {
    left: leftPanelEl.querySelector(".panel-scroll")?.scrollTop || 0,
    center: centerStageEl.scrollTop || 0,
    right: rightPanelEl.querySelector(".panel-scroll")?.scrollTop || 0
  };
}

function restoreScrollState(scroll) {
  requestAnimationFrame(() => {
    const left = leftPanelEl.querySelector(".panel-scroll");
    const right = rightPanelEl.querySelector(".panel-scroll");
    if (left) left.scrollTop = scroll.left;
    centerStageEl.scrollTop = scroll.center;
    if (right) right.scrollTop = scroll.right;
  });
}

function renderAll(options = {}) {
  if (!state) return;
  const scroll = options.preserveScroll ? captureScrollState() : null;
  renderHeader();
  renderModeSwitch();
  if (state.mode === "exam" && state.paperData) {
    renderExamStepper();
    renderExamLeftPanel();
    renderExamCenter();
    renderExamRightPanel();
  } else {
    renderStepper();
    renderLeftPanel();
    renderCenterStage();
    renderRightPanel();
  }
  const badge = document.getElementById("wordCountBadge");
  if (badge) badge.textContent = String(state.wordbook.length);
  if (scroll) restoreScrollState(scroll);
  if (!options.preserveScroll) centerStageEl.scrollTop = 0;
  syncPlaybackUI(audio.currentTime || 0);
}

function renderHeader() {
  const processingStatus = state.material === "upload" ? state.processing?.status : null;
  const tagLabel = processingStatus === "queued" || processingStatus === "processing"
    ? "AI 处理中"
    : processingStatus === "failed"
      ? "处理失败"
      : state.tag;
  sessionTitleEl.innerHTML = `
    <span class="title-dot"></span>
    <strong>${escapeHtml(state.title)}</strong>
    <span class="title-tag">${escapeHtml(tagLabel)}</span>
    ${icon("chevronRight", "sm")}
  `;
  updateSessionClockUI();
}

function updateSessionClockUI() {
  if (!sessionClockEl || !state) return;
  if (state.mode === "exam" && state.paperData) {
    const remaining = Number.isFinite(state.examRemaining)
      ? state.examRemaining
      : (Number(state.paperData.time_limit_minutes) || 25) * 60;
    const label = state.examSubmitted ? "已交卷" : `剩余 ${formatTime(Math.ceil(remaining), true)}`;
    sessionClockEl.innerHTML = `${icon("clock", "sm")}<span>${label}</span>`;
    return;
  }
  const elapsed = state.step === 6 ? state.elapsed : Math.floor((Date.now() - state.startedAt) / 1000);
  sessionClockEl.innerHTML = `${icon("clock", "sm")}<span>${formatTime(elapsed, true)}</span>`;
}

function renderModeSwitch() {
  document.querySelectorAll("#modeSwitch button").forEach((button) => {
    button.classList.toggle("active", button.dataset.mode === state.mode);
  });
}

function renderStepper() {
  stepperEl.innerHTML = STEPS.map((step, index) => {
    const isActive = state.step === step.id;
    const isDone = state.visited.has(step.id) && !isActive;
    const divider = index < STEPS.length - 1 ? '<span class="step-divider" aria-hidden="true"></span>' : "";
    return `
      <button type="button" class="step-btn ${isActive ? "active" : ""} ${isDone ? "done" : ""}"
        data-action="go-step" data-step="${step.id}" title="直接进入${step.label}">
        <span class="step-num">${isDone ? icon("check", "sm") : step.id}</span>
        <span>${step.label}</span>
      </button>
      ${divider}
    `;
  }).join("");
}

function getExamFlatQuestions() {
  if (!state.paperData) return [];
  const items = [];
  state.paperData.groups.forEach((group, groupIndex) => {
    (group.questions || []).forEach((question, questionIndex) => {
      items.push({
        key: `${group.id}:${question.number ?? questionIndex}`,
        groupIndex,
        questionIndex,
        group,
        section: state.paperData.sections.find((section) => section.key === group.section_key) || {},
        question
      });
    });
  });
  return items;
}

function getExamAnswerCount() {
  return getExamFlatQuestions().filter((item) => state.examAnswers[item.key] != null).length;
}

function calculateExamResult() {
  const items = getExamFlatQuestions();
  const sections = new Map();
  const types = new Map();
  let score = 0;
  let maxScore = 0;
  let correct = 0;

  items.forEach(({ section, question, key }) => {
    const points = Number(question.points) || 0;
    const sectionKey = section.key || "-";
    if (!sections.has(sectionKey)) {
      sections.set(sectionKey, {
        key: sectionKey,
        label: section.label || sectionKey,
        shortLabel: section.short_label || section.label || sectionKey,
        weightPercent: section.weight_percent || 0,
        correct: 0,
        total: 0,
        score: 0,
        maxScore: 0
      });
    }
    const sectionStat = sections.get(sectionKey);
    sectionStat.total += 1;
    sectionStat.maxScore += points;
    maxScore += points;

    const type = question.type || "未分类";
    if (!types.has(type)) types.set(type, { type, correct: 0, total: 0 });
    types.get(type).total += 1;

    if (state.examAnswers[key] === question.answer) {
      correct += 1;
      score += points;
      sectionStat.correct += 1;
      sectionStat.score += points;
      types.get(type).correct += 1;
    }
  });

  return {
    score: Math.round(score * 10) / 10,
    maxScore: Math.round(maxScore * 10) / 10,
    correct,
    total: items.length,
    answered: getExamAnswerCount(),
    sections: [...sections.values()],
    types: [...types.values()].sort((a, b) => b.total - a.total).slice(0, 8)
  };
}

function renderExamStepper() {
  const paper = state.paperData;
  const sections = paper.sections || [];
  const activeGroup = paper.groups[state.examCurrentGroup];
  stepperEl.innerHTML = `
    <div class="exam-stepper-label">
      <span class="soft-pill dark">全真模考</span>
      <strong>${escapeHtml(paper.short_title || paper.title)}</strong>
    </div>
    <div class="exam-section-track">
      ${sections.map((section) => {
        const active = activeGroup?.section_key === section.key && state.examStarted && !state.examAudioFinished;
        const done = (section.groups || []).every((group) => {
          const index = paper.groups.findIndex((item) => item.id === group.id);
          return index >= 0 && state.examGroupHeard.has(index);
        });
        return `
          <span class="exam-section-node ${active ? "active" : ""} ${done ? "done" : ""}">
            <b>${escapeHtml(section.key)}</b>${escapeHtml(section.short_label || section.label)}
          </span>
        `;
      }).join("")}
    </div>
  `;
}

function renderExamLeftPanel() {
  const paper = state.paperData;
  let groupIndex = 0;
  const sectionMarkup = (paper.sections || []).map((section) => {
    const groups = (section.groups || []).map((group) => {
      const index = groupIndex++;
      const heard = state.examGroupHeard.has(index);
      const active = state.examCurrentGroup === index && state.examStarted && !state.examAudioFinished;
      const start = group.questions?.[0]?.number;
      const end = group.questions?.[group.questions.length - 1]?.number;
      return `
        <button type="button" class="exam-group-row ${active ? "active" : ""} ${heard ? "heard" : ""}"
          data-action="exam-jump-group" data-group-index="${index}">
          <span class="exam-group-num">${heard ? icon("check", "sm") : active ? icon("volume", "sm") : String(index + 1).padStart(2, "0")}</span>
          <span class="exam-group-copy">
            <strong>${escapeHtml(group.title)}</strong>
            <small>Questions ${start}–${end} · ${formatTime(group.duration || 0)}</small>
          </span>
          <span class="exam-group-state">${active ? "播放中" : heard ? "已播放" : "待播放"}</span>
        </button>
      `;
    }).join("");
    return `
      <section class="exam-outline-section">
        <div class="exam-outline-head">
          <span><b>${escapeHtml(section.key)}</b>${escapeHtml(section.label)}</span>
          <em>${section.weight_percent}%</em>
        </div>
        <div class="exam-group-list">${groups}</div>
      </section>
    `;
  }).join("");

  let footerAction;
  if (!state.examStarted) {
    footerAction = `<button class="btn lime wide" type="button" data-action="exam-start">${icon("play")} 开始整套音频</button>`;
  } else if (!state.examAudioFinished) {
    footerAction = `<button class="btn wide" type="button" disabled><span class="live-dot playing" style="background:var(--orange)"></span> 整套音频播放中 · 请继续作答</button>`;
  } else if (!state.examSubmitted) {
    footerAction = `<button class="btn primary wide" type="button" data-action="exam-submit">${icon("finish")} 交卷并计算成绩</button>`;
  } else {
    footerAction = `<button class="btn primary wide" type="button" data-action="exam-restart">${icon("refresh")} 重新进行本套模考</button>`;
  }

  leftPanelEl.innerHTML = `
    <div class="panel-header">
      <div>
        <p class="eyebrow">EXAM PAPER · ${escapeHtml(paper.exam || "CET")}</p>
        <h2 class="panel-title">${escapeHtml(paper.short_title || "全真模考")}</h2>
        <p class="panel-description">${paper.question_count} 题 · 限时 ${paper.time_limit_minutes} 分钟 · 满分 ${paper.full_score}</p>
      </div>
      <span class="soft-pill lime">${state.examSubmitted ? "已交卷" : state.examStarted ? "进行中" : "待开始"}</span>
    </div>
    <div class="panel-scroll">
      <div class="exam-overview-grid">
        <div><strong>${paper.question_count}</strong><span>总题数</span></div>
        <div><strong>${paper.time_limit_minutes}</strong><span>分钟</span></div>
        <div><strong>${paper.full_score}</strong><span>满分</span></div>
      </div>
      ${sectionMarkup}
      <div class="tip-box blue">
        <strong>考场播放规则</strong>
        开始后整套音频按 Section 顺序连续播放，只播一遍，不提供暂停、倍速和回退。答题区可以随时滚动并修改答案。
      </div>
    </div>
    <div class="panel-footer">${footerAction}</div>
  `;
}

function renderExamCenter() {
  const paper = state.paperData;
  const group = paper.groups[state.examCurrentGroup] || paper.groups[0];
  const flat = getExamFlatQuestions();
  const answered = getExamAnswerCount();
  const questionStart = group.questions?.[0]?.number;
  const questionEnd = group.questions?.[group.questions.length - 1]?.number;
  const statusLabel = !state.examStarted ? "等待开始" : state.examAudioFinished ? "整套音频已播完" : "音频播放中";

  const sectionMarkup = (paper.sections || []).map((section) => {
    const items = flat.filter((item) => item.section.key === section.key);
    const groupMarkup = (section.groups || []).map((sectionGroup) => {
      const groupIndex = paper.groups.findIndex((item) => item.id === sectionGroup.id);
      const groupItems = items.filter((item) => item.groupIndex === groupIndex);
      const start = groupItems[0]?.question.number;
      const end = groupItems[groupItems.length - 1]?.question.number;
      const active = groupIndex === state.examCurrentGroup && state.examStarted && !state.examAudioFinished;
      return `
        <div class="exam-group-block ${active ? "playing" : ""}" id="exam-group-${groupIndex}">
          <div class="exam-group-heading">
            <div>
              <span class="soft-pill ${active ? "orange" : ""}">${active ? "当前播放" : sectionGroup.group_type || "听力材料"}</span>
              <strong>${escapeHtml(sectionGroup.title)}</strong>
            </div>
            <span>Questions ${start} to ${end} are based on the ${sectionGroup.group_type === "长对话" ? "conversation" : sectionGroup.group_type === "短篇新闻" ? "news report" : "passage"} you have just heard.</span>
          </div>
          <div class="exam-question-list">
            ${groupItems.map((item) => renderExamQuestion(item)).join("")}
          </div>
        </div>
      `;
    }).join("");
    return `
      <section class="exam-book-section">
        <div class="exam-book-section-head">
          <div><span>${escapeHtml(section.key)}</span><h3>${escapeHtml(section.label)}</h3></div>
          <em>本部分占总分 ${section.weight_percent}%</em>
        </div>
        ${groupMarkup}
      </section>
    `;
  }).join("");

  centerStageEl.innerHTML = `
    <section class="exam-player-card">
      <div class="exam-player-top">
        <div>
          <span class="exam-label">${icon("headphones", "sm")} 考场音频 · ${escapeHtml(group.section_label)}</span>
          <h2>${escapeHtml(group.title)}</h2>
          <p>Questions ${questionStart}–${questionEnd} · ${escapeHtml(group.topic || group.group_type || "听力材料")}</p>
        </div>
        <span class="exam-once-pill">${icon("lock", "sm")} 只播放一遍</span>
      </div>
      <div class="exam-audio-track" aria-label="考场音频进度">
        <span id="examProgressFill"></span>
      </div>
      <div class="exam-time-row">
        <span><b id="timeCurrent">0:00</b> / <span id="timeTotal">${formatTime(group.duration || 0)}</span></span>
        <span>${state.examStarted && !state.examAudioFinished ? `当前第 ${state.examCurrentGroup + 1} / ${paper.groups.length} 段` : statusLabel}</span>
      </div>
      <div class="exam-player-footer">
        ${!state.examStarted ? `
          <button class="btn lime" type="button" data-action="exam-start">${icon("play")} 开始播放整套音频</button>
          <span>开始后音频连续播放，不能暂停、倍速或回退</span>
        ` : state.examAudioFinished ? `
          <span class="exam-finished-note">${icon("check", "sm")} 整套音频已经播放结束，请检查答案后交卷</span>
        ` : `
          <span class="exam-playing-note"><span class="live-dot playing"></span> 音频播放中 · 可在下方答题区作答</span>
        `}
      </div>
    </section>

    <section class="exam-question-book">
      <div class="exam-book-head">
        <div>
          <p class="eyebrow">ANSWER BOOKLET</p>
          <h2 class="section-title">答题区</h2>
        </div>
        <div class="exam-book-progress">
          <span>已答 ${answered} / ${flat.length}</span>
          <div><i style="width:${flat.length ? (answered / flat.length) * 100 : 0}%"></i></div>
        </div>
      </div>
      ${sectionMarkup}
    </section>
  `;
  syncExamPlaybackUI(audio.currentTime || 0);
}

function renderExamQuestion(item) {
  const { question, groupIndex, questionIndex, key } = item;
  const chosen = state.examAnswers[key];
  const submitted = state.examSubmitted;
  const isCorrect = submitted && chosen === question.answer;
  const optionMarkup = question.options.map((option, optionIndex) => {
    let cls = chosen === optionIndex ? "selected" : "";
    if (submitted && optionIndex === question.answer) cls += " correct-answer";
    if (submitted && chosen === optionIndex && chosen !== question.answer) cls += " wrong-answer";
    return `
      <button type="button" class="option-btn ${cls}" data-action="exam-answer" data-group-index="${groupIndex}"
        data-question-index="${questionIndex}" data-option="${optionIndex}" ${submitted ? "disabled" : ""}>
        <span class="letter">${String.fromCharCode(65 + optionIndex)}</span>
        <span>${escapeHtml(option)}</span>
      </button>
    `;
  }).join("");

  return `
    <article class="exam-question ${chosen != null ? "answered" : ""} ${submitted ? (isCorrect ? "correct" : "wrong") : ""}" data-exam-number="${question.number}">
      <div class="exam-question-head">
        <span class="exam-q-number">Q${question.number}</span>
        <span class="soft-pill">${escapeHtml(question.type || "听力选择")}</span>
        <span class="exam-points">${Number(question.points || 0).toFixed(1)} 分</span>
        ${submitted ? `<span class="soft-pill ${isCorrect ? "lime" : "orange"}">${isCorrect ? "正确" : chosen == null ? "未作答" : "错误"}</span>` : ""}
      </div>
      <h4>${escapeHtml(question.stem)}</h4>
      <div class="options">${optionMarkup}</div>
      ${submitted ? `
        <div class="exam-analysis ${isCorrect ? "correct" : "wrong"}">
          <strong>${isCorrect ? "答对了" : `正确答案 ${String.fromCharCode(65 + question.answer)}`}</strong>
          <p>${escapeHtml(question.explanation || "请结合原文定位答案。")}</p>
          ${question.traps?.length ? `<div class="trap-chips">${question.traps.map((trap) => `<span>${escapeHtml(trap)}</span>`).join("")}</div>` : ""}
        </div>
      ` : ""}
      ${submitted && chosen != null && !isCorrect ? renderDiagnosisInline(question, item.group.id) : ""}
    </article>
  `;
}

function renderExamRightPanel() {
  const flat = getExamFlatQuestions();
  if (state.examSubmitted) {
    renderExamResultPanel();
    return;
  }
  const answered = getExamAnswerCount();
  const paper = state.paperData;
  const activeGroup = paper.groups[state.examCurrentGroup];
  const questionGrid = (paper.sections || []).map((section) => {
    const items = flat.filter((item) => item.section.key === section.key);
    return `
      <div class="answer-sheet-section">
        <div class="answer-sheet-head"><span><b>${escapeHtml(section.key)}</b>${escapeHtml(section.short_label || section.label)}</span><em>${items.length} 题</em></div>
        <div class="answer-grid">
          ${items.map((item) => {
            const hasAnswer = state.examAnswers[item.key] != null;
            const playing = item.groupIndex === state.examCurrentGroup && state.examStarted && !state.examAudioFinished;
            return `<button type="button" class="${hasAnswer ? "answered" : ""} ${playing ? "playing" : ""}" data-action="exam-jump-question" data-question-number="${item.question.number}">${item.question.number}</button>`;
          }).join("")}
        </div>
      </div>
    `;
  }).join("");

  let footer;
  if (!state.examStarted) footer = '<button class="btn wide" type="button" disabled>请先开始整套音频</button>';
  else if (!state.examAudioFinished) footer = '<button class="btn wide" type="button" disabled><span class="live-dot playing" style="background:var(--orange)"></span> 音频未播完，暂不可交卷</button>';
  else footer = `<button class="btn primary wide" type="button" data-action="exam-submit">${icon("finish")} 交卷并计算成绩</button>`;

  rightPanelEl.innerHTML = `
    <div class="panel-header">
      <div>
        <p class="eyebrow">ANSWER SHEET</p>
        <h2 class="panel-title">答题卡</h2>
        <p class="panel-description">点击题号可跳转到对应题目。开始后仍可修改答案，交卷后统一判分。</p>
      </div>
      <span class="soft-pill lime">${answered}/${flat.length}</span>
    </div>
    <div class="panel-scroll">
      <div class="gate-label"><span>作答进度</span><span>${answered} / ${flat.length}</span></div>
      <div class="gate-progress"><span style="width:${flat.length ? (answered / flat.length) * 100 : 0}%"></span></div>
      <div class="answer-sheet">${questionGrid}</div>

      <div class="right-subsection">
        <h3 class="subsection-title">本卷分值结构 <span>加权计分</span></h3>
        <div class="exam-weight-list">
          ${(paper.sections || []).map((section) => {
            const sectionItems = flat.filter((item) => item.section.key === section.key);
            const points = sectionItems[0]?.question.points || 0;
            return `
              <div class="exam-weight-row">
                <span><b>${escapeHtml(section.key)}</b>${escapeHtml(section.short_label || section.label)}</span>
                <strong>${section.weight_percent}%</strong>
                <small>${sectionItems.length} 题 · 每题 ${Number(points).toFixed(1)} 分</small>
              </div>
            `;
          }).join("")}
        </div>
      </div>

      <div class="tip-box ${state.examAudioFinished ? "green" : "blue"}">
        <strong>${state.examAudioFinished ? "音频已播放完成" : "模考进行中"}</strong>
        ${activeGroup ? `当前音轨：${escapeHtml(activeGroup.title)}。` : ""}交卷后会按 Section 权重计算约 249 分制得分，并给出分题型正确率和陷阱标记。
      </div>
    </div>
    <div class="panel-footer">${footer}</div>
  `;
}

function renderExamResultPanel() {
  const result = calculateExamResult();
  const accuracy = result.total ? Math.round((result.correct / result.total) * 100) : 0;
  const diagnosisEntries = Object.values(state.diagnoses || {});
  const readyDiagnoses = diagnosisEntries.filter((item) => item.status === "ready");
  const pendingDiagnoses = diagnosisEntries.filter((item) => item.status === "pending").length;
  const diagnosisCounts = {};
  readyDiagnoses.forEach((item) => {
    const label = item.primary?.label || "其他错因";
    diagnosisCounts[label] = (diagnosisCounts[label] || 0) + 1;
  });
  const diagnosisEngines = [...new Set(readyDiagnoses.map((item) => item.providerLabel).filter(Boolean))];
  const diagnosisEngineLabel = diagnosisEngines.length ? diagnosisEngines.join(" / ") : "错因诊断";
  const diagnosisMarkup = Object.entries(diagnosisCounts)
    .sort((a, b) => b[1] - a[1])
    .slice(0, 5)
    .map(([label, count]) => `<div><span>${escapeHtml(label)}</span><strong>${count}</strong></div>`)
    .join("");
  rightPanelEl.innerHTML = `
    <div class="panel-header">
      <div>
        <p class="eyebrow">EXAM REPORT</p>
        <h2 class="panel-title">模考成绩</h2>
        <p class="panel-description">按真实 Section 分值加权计算，结果约为 249 分制。</p>
      </div>
      <span class="soft-pill lime">已交卷</span>
    </div>
    <div class="panel-scroll">
      <div class="exam-score-card">
        <span>加权得分</span>
        <strong>${result.score.toFixed(1)}<small>/ ${result.maxScore.toFixed(1)}</small></strong>
        <p>答对 ${result.correct} / ${result.total} 题 · 正确率 ${accuracy}%</p>
      </div>

      ${diagnosisMarkup || pendingDiagnoses ? `
        <h3 class="subsection-title">本次错因诊断 <span>${escapeHtml(diagnosisEngineLabel)} · ${pendingDiagnoses ? `${pendingDiagnoses} 题定位中` : `${readyDiagnoses.length} 题已定位`}</span></h3>
        <div class="exam-type-grid" style="margin-bottom:15px">${diagnosisMarkup || '<div><span>正在定位错因…</span><strong>…</strong></div>'}</div>
      ` : ""}

      <h3 class="subsection-title">分 Section 得分</h3>
      <div class="exam-result-sections">
        ${result.sections.map((section) => {
          const pct = section.maxScore ? (section.score / section.maxScore) * 100 : 0;
          return `
            <div class="exam-result-section">
              <div><span><b>${escapeHtml(section.key)}</b>${escapeHtml(section.shortLabel)}</span><strong>${section.score.toFixed(1)} / ${section.maxScore.toFixed(1)}</strong></div>
              <div class="gate-progress"><span style="width:${pct}%"></span></div>
              <small>答对 ${section.correct}/${section.total} · 权重 ${section.weightPercent}%</small>
            </div>
          `;
        }).join("")}
      </div>

      <h3 class="subsection-title" style="margin-top:15px">分题型表现</h3>
      <div class="exam-type-grid">
        ${result.types.map((item) => `
          <div><span>${escapeHtml(item.type)}</span><strong>${item.correct}/${item.total}</strong></div>
        `).join("")}
      </div>

      <div class="tip-box green">
        <strong>下一步怎么练</strong>
        错题已经标出依据句、解释和干扰项类型。可以切换到“专项自由练”，针对失分 Section 或题型单独重听。
      </div>
    </div>
    <div class="panel-footer" style="display:flex;gap:7px">
      <button class="btn" type="button" data-action="open-material-library">${icon("headphones", "sm")} 换套试卷</button>
      <button class="btn primary" style="flex:1" type="button" data-action="exam-restart">${icon("refresh", "sm")} 重新模考</button>
    </div>
  `;
}

function loadExamGroupAudio(index, options = {}) {
  if (!state.paperData) return;
  const group = state.paperData.groups[index];
  if (!group) return;
  state.examCurrentGroup = index;
  state.materialId = group.id;
  state.audioSrc = group.audio_url;
  state.duration = Number(group.duration) || 1;
  state.sentences = normalizeMaterialSentences(group.sentences);
  state.questions = group.questions || [];
  state.wordbook = group.wordbook || [];
  state.currentSentence = 0;
  audio.pause();
  audio.removeAttribute("src");
  audio.preload = "auto";
  audio.src = state.audioSrc;
  audio.load();
  audio.playbackRate = 1;
  if (options.autoplay) {
    const tryPlay = () => audio.play().catch(() => showToast("音频自动续播失败，请点击继续播放"));
    if (audio.readyState >= 2) tryPlay();
    else audio.addEventListener("canplay", tryPlay, { once: true });
  }
}

function startExamPlayback() {
  if (!state.paperData || state.examSubmitted) return;
  if (state.examStarted) {
    showToast("考场模拟开始后音频连续播放，不能暂停或回退");
    return;
  }
  state.examStarted = true;
  state.examStartTime = Date.now();
  state.examRemaining = (Number(state.paperData.time_limit_minutes) || 25) * 60;
  state.examAudioFinished = false;
  loadExamGroupAudio(0, { autoplay: true });
  renderAll({ preserveScroll: true });
  showToast("整套音频开始播放，只播一遍");
}

function completeExamGroupAudio() {
  if (!state.paperData || state.examSubmitted) return;
  audio.pause();
  const completedIndex = state.examCurrentGroup;
  state.examGroupHeard.add(completedIndex);
  const nextIndex = completedIndex + 1;
  if (nextIndex < state.paperData.groups.length) {
    loadExamGroupAudio(nextIndex, { autoplay: true });
    renderAll({ preserveScroll: true });
    return;
  }
  state.examAudioFinished = true;
  state.playing = false;
  renderAll({ preserveScroll: true });
  showToast("整套音频播放结束，请检查答案后交卷");
}

function submitExam(autoSubmit = false) {
  if (!state.paperData || state.examSubmitted) return;
  audio.pause();
  state.examSubmitted = true;
  state.examAudioFinished = true;
  state.diagnoses = {};
  const wrongItems = [];
  getExamFlatQuestions().forEach((item) => {
    const chosen = state.examAnswers[item.key];
    if (chosen == null) return;
    const correct = chosen === item.question.answer;
    trackEvent("answer", {
      materialId: state.paperId,
      groupId: item.group.id,
      paperId: state.paperId,
      step: 1,
      questionId: item.question.id,
      questionNumber: item.question.number,
      questionType: item.question.type || item.question.question_type || "",
      dimension: questionDimension(item.question),
      selected: chosen,
      answer: item.question.answer,
      correct,
      stem: item.question.stem,
      options: item.question.options,
      evidence: item.question.evidence,
      evidenceText: item.group.sentences?.[item.question.evidence]?.text || ""
    });
    if (!correct) wrongItems.push({ ...item, chosen });
  });
  const result = calculateExamResult();
  renderAll({ resetScroll: true });
  wrongItems.forEach((item) => {
    requestDiagnosis({
      groupId: item.group.id,
      materialId: state.paperId,
      paperId: state.paperId,
      question: item.question,
      selected: item.chosen,
      questionNumber: item.question.number
    });
  });
  setTimeout(refreshProfileBadge, 1000);
  showToast(`${autoSubmit ? "时间到，已自动交卷" : "交卷成功"}：${result.score.toFixed(1)} / ${result.maxScore.toFixed(1)} 分`);
}

function scrollToExamQuestion(number) {
  const target = centerStageEl.querySelector(`[data-exam-number="${number}"]`);
  if (target) target.scrollIntoView({ behavior: "smooth", block: "center" });
}

function scrollToExamGroup(index) {
  const target = centerStageEl.querySelector(`#exam-group-${index}`);
  if (target) target.scrollIntoView({ behavior: "smooth", block: "start" });
}

function syncExamPlaybackUI(currentTime) {
  const duration = state.duration || audio.duration || 1;
  const progress = Math.max(0, Math.min(1, currentTime / duration));
  const fill = document.getElementById("examProgressFill");
  const current = document.getElementById("timeCurrent");
  const total = document.getElementById("timeTotal");
  if (fill) fill.style.width = `${progress * 100}%`;
  if (current) current.textContent = formatTime(currentTime);
  if (total) total.textContent = formatTime(duration);
}

function renderLeftPanel() {
  if (state.step <= 2) {
    renderQuestionPanel();
  } else {
    renderReviewPanel();
  }
}

function renderQuestionPanel() {
  const isStep1 = state.step === 1;
  const heading = isStep1
    ? { eyebrow: "STEP 01 · 盲听", title: "先做题，不急着看原文", desc: "只播放音频，不给原文。完成后统一核对答案。" }
    : { eyebrow: "STEP 02 · 核对", title: "对答案，找到依据句", desc: "错题的答案依据句已自动加入卡点，你也可以在右侧手动调整。" };

  const list = state.questions.length
    ? state.questions.map((question, questionIndex) => renderQuestionCard(question, questionIndex, isStep1)).join("")
    : `
      <div class="empty-note">
        <strong>无题目模式</strong><br />
        这份材料没有附带题目。盲听完整段音频后，直接进入卡点定位。
      </div>
    `;

  let button = "";
  if (isStep1) {
    const allAnswered = state.questions.length === 0 || state.questions.every((question) => state.answers[question.id] != null);
    button = `
      <button class="btn primary wide" type="button" data-action="grade-next">
        ${state.questions.length ? (allAnswered ? "核对答案，进入定位" : "跳过答题，直接去定位") : "完成盲听，自由选择下一步"}
        ${icon("arrowRight")}
      </button>
    `;
  } else {
    const answeredCount = Object.keys(state.answers).length;
    button = `
      <button class="btn primary wide" type="button" data-action="next-from-step2">
        ${state.stuck.size ? `带着 ${state.stuck.size} 个卡点看原文` : "暂不标记，直接看原文"}
        ${icon("arrowRight")}
      </button>
      ${state.questions.length ? `<div class="panel-description" style="margin-top:8px;text-align:center">本次完成 ${answeredCount} 题，答对 ${questionCorrectCount()} 题</div>` : ""}
    `;
  }

  leftPanelEl.innerHTML = `
    <div class="panel-header">
      <div>
        <p class="eyebrow">${heading.eyebrow}</p>
        <h2 class="panel-title">${heading.title}</h2>
        <p class="panel-description">${heading.desc}</p>
      </div>
      <span class="soft-pill ${isStep1 ? "orange" : "lime"}">${isStep1 ? "原文已隐藏" : "已完成核对"}</span>
    </div>
    <div class="panel-scroll">
      <div class="question-list">${list}</div>
    </div>
    <div class="panel-footer">${button}</div>
  `;
}

function renderQuestionCard(question, questionIndex, isStep1) {
  const selected = state.answers[question.id];
  const correct = selected === question.answer;
  let optionMarkup;

  if (isStep1) {
    optionMarkup = question.options.map((option, optionIndex) => `
      <button type="button" class="option-btn ${selected === optionIndex ? "selected" : ""}"
        data-action="select-option" data-question="${question.id}" data-option="${optionIndex}">
        <span class="letter">${String.fromCharCode(65 + optionIndex)}</span>
        <span>${escapeHtml(option)}</span>
      </button>
    `).join("");
  } else {
    optionMarkup = question.options.map((option, optionIndex) => {
      let cls = "";
      if (optionIndex === question.answer) cls = "correct-answer";
      if (selected === optionIndex && selected !== question.answer) cls = "wrong-answer";
      return `
        <button type="button" class="option-btn ${cls}" disabled>
          <span class="letter">${String.fromCharCode(65 + optionIndex)}</span>
          <span>${escapeHtml(option)}</span>
        </button>
      `;
    }).join("");
  }

  const note = !isStep1
    ? `
      <div class="answer-note">
        <strong>${correct ? "回答正确" : `你选了 ${selected == null ? "—" : String.fromCharCode(65 + selected)} · 正确答案 ${String.fromCharCode(65 + question.answer)}`}</strong>
        · 依据句
        <button type="button" class="evidence-jump" data-action="jump-evidence" data-sentence="${question.evidence}">S${String(question.evidence + 1).padStart(2, "0")}</button>
        ${correct ? "" : `<br />${escapeHtml(question.explanation)}`}
        ${question.traps?.length ? `<div class="trap-chips">${question.traps.map((trap) => `<span>${escapeHtml(trap)}</span>`).join("")}</div>` : ""}
      </div>
    `
    : "";

  return `
    <article class="question-card ${!isStep1 ? (correct ? "correct" : "wrong") : ""}">
      <div class="question-meta">
        <span class="question-index"><b>${questionIndex + 1}</b> ${escapeHtml(question.type || `QUESTION ${questionIndex + 1}`)}</span>
        ${selected == null ? '<span class="soft-pill">待作答</span>' : !isStep1 ? `<span class="soft-pill ${correct ? "lime" : "orange"}">${correct ? "正确" : "需重听"}</span>` : '<span class="soft-pill blue">已选择</span>'}
      </div>
      <h3 class="question-stem">${escapeHtml(question.stem)}</h3>
      <div class="options">${optionMarkup}</div>
      ${note}
      ${!isStep1 && selected != null && !correct ? renderDiagnosisInline(question, state.materialId) : ""}
    </article>
  `;
}

function renderReviewPanel() {
  const isRecap = state.step === 6;
  const reviewCards = state.questions.length
    ? state.questions.map((question, index) => `
        <article class="review-card" data-action="jump-evidence" data-sentence="${question.evidence}">
          <div class="review-card-top">
            <span class="question-index"><b>${index + 1}</b> ${escapeHtml(question.type || "题目")}</span>
            <span class="soft-pill lime">${String.fromCharCode(65 + question.answer)} · S${String(question.evidence + 1).padStart(2, "0")}</span>
          </div>
          <p class="review-stem">${escapeHtml(question.stem)}</p>
          <div class="review-answer"><strong>答案：</strong>${escapeHtml(question.options[question.answer])}</div>
          <div class="mini-chips">
            ${question.replacements.map((item) => `<span class="mini-chip replace">${escapeHtml(item.from)} → ${escapeHtml(item.to)}</span>`).join("")}
            ${question.signals.slice(0, 3).map((signal) => `<span class="mini-chip signal">#${escapeHtml(signal)}</span>`).join("")}
          </div>
        </article>
      `).join("")
    : '<div class="empty-note">这份导入材料未附带题目，复盘卡会保留你的卡点句和生词。</div>';

  leftPanelEl.innerHTML = `
    <div class="panel-header">
      <div>
        <p class="eyebrow">${isRecap ? "RECAP · 考点清单" : "QUESTION MAP · 题目回顾"}</p>
        <h2 class="panel-title">${isRecap ? "这道题的替换关系" : "题目与同义替换"}</h2>
        <p class="panel-description">${isRecap ? "把听到的原词与正确选项并排看，形成条件反射。" : "点击任意一题，可回到对应依据句重听。"}</p>
      </div>
      <span class="soft-pill blue">${state.questions.length} 题</span>
    </div>
    <div class="panel-scroll">
      <div class="review-stack">${reviewCards}</div>
    </div>
  `;
}

function renderCenterStage() {
  if (state.step === 6) {
    renderRecapStage();
    return;
  }
  renderPlayerStage();
}

function isBlindStep() {
  return state.step === 1 || state.step === 2 || state.step === 5;
}

function renderPlayerStage() {
  const sentence = getSentence();
  const duration = state.duration || 1;
  const markerMarkup = state.sentences
    .slice(1)
    .map((item) => `<span class="wave-sentence-marker" style="left:${Math.min(100, (item.start / duration) * 100)}%"></span>`)
    .join("");
  const abBand = getAbRange()
    ? `<span class="wave-ab-band" style="left:${(state.abA / duration) * 100}%;width:${((state.abB - state.abA) / duration) * 100}%"></span>`
    : "";
  const bars = WAVE_HEIGHTS.map((height, index) => `<span class="wave-bar" data-wave-index="${index}" style="height:${height}%"></span>`).join("");

  const nowMarkup = renderNowSentence();
  const listMarkup = renderCenterSentenceList();

  centerStageEl.innerHTML = `
    <section class="player-card" aria-label="音频播放器">
      <div class="player-top">
        <div class="player-label">
          <span class="live-dot ${state.playing ? "playing" : ""}" id="liveDot"></span>
          <span>精听播放器</span>
        </div>
        <div class="player-top-meta">
          ${isBlindStep() ? `<span class="dark-pill">${icon("eyeOff", "sm")} 原文已隐藏</span>` : ""}
          <span class="dark-pill">${state.loop ? `${icon("repeat", "sm")} 单句循环` : "顺序播放"}</span>
          <span class="dark-pill lime" id="speedPill">${state.speed.toFixed(2)}×</span>
        </div>
      </div>

      <div class="waveform-wrap" id="waveform" role="slider" aria-label="播放进度" aria-valuemin="0" aria-valuemax="${Math.round(duration)}" aria-valuenow="0" tabindex="0">
        <div class="waveform-bars">${bars}</div>
        ${markerMarkup}
        ${abBand}
        <span class="waveform-playhead" id="wavePlayhead" style="left:0%"></span>
      </div>

      <div class="time-row">
        <span><span class="time-current" id="timeCurrent">0:00</span> / <span id="timeTotal">${formatTime(duration)}</span></span>
        <span id="timeSentence">句 ${String(state.currentSentence + 1).padStart(2, "0")} / ${String(state.sentences.length).padStart(2, "0")}</span>
      </div>

      <div class="player-controls">
        <button class="transport-btn" type="button" data-action="prev-sentence" aria-label="上一句">${icon("prev")}</button>
        <button class="play-main" id="playButton" type="button" data-action="toggle-play" aria-label="${state.playing ? "暂停" : "播放"}">
          ${icon(state.playing ? "pause" : "play", "lg")}
        </button>
        <button class="transport-btn" type="button" data-action="next-sentence" aria-label="下一句">${icon("next")}</button>
        <button class="tool-btn ${state.loop ? "active" : ""}" type="button" data-action="toggle-loop" aria-label="单句循环" title="单句循环">${icon("repeat")}</button>
        <span class="player-spacer"></span>
        <div class="speed-box" aria-label="播放速度">
          <button class="speed-step" type="button" data-action="speed-down" aria-label="减速">${icon("minus", "sm")}</button>
          <span class="speed-value" id="speedValue">${state.speed.toFixed(2)}×</span>
          <button class="speed-step" type="button" data-action="speed-up" aria-label="加速">${icon("plus", "sm")}</button>
        </div>
        <div class="ab-group" aria-label="A B 打点">
          <button class="ab-btn ${state.abA != null ? "active" : ""}" type="button" data-action="set-a" title="设置 A 点">A</button>
          <button class="ab-btn ${state.abB != null ? "active" : ""}" type="button" data-action="set-b" title="设置 B 点">B</button>
          <button class="ab-btn" type="button" data-action="clear-ab" title="清除 A/B">${icon("x", "sm")}</button>
        </div>
        <button class="slow-btn" type="button" data-action="slow" title="按住 0.5× 慢放">${icon("slow", "sm")}<span>按住 0.5×</span></button>
      </div>

      ${nowMarkup}
    </section>
    <section class="transcript-card" aria-label="句列表">
      <div class="section-header">
        <div>
          <h3 class="section-title">${getTranscriptTitle()}</h3>
          <p class="section-caption">${getTranscriptCaption()}</p>
        </div>
        <span class="soft-pill ${state.stuck.size ? "orange" : ""}">${state.stuck.size ? `${state.stuck.size} 个卡点句` : "尚未标记卡点"}</span>
      </div>
      <div class="sentence-list">${listMarkup}</div>
    </section>
  `;
  syncPlaybackUI(audio.currentTime || 0);
}

function getTranscriptTitle() {
  if (state.step === 1) return "音频句段导航";
  if (state.step === 2) return "逐句定位卡点";
  if (state.step === 3) return "原文精听";
  if (state.step === 4) return "卡点句循环队列";
  return "遮原文复听队列";
}

function getTranscriptCaption() {
  if (state.step === 1) return "原文保持隐藏，点击任意句段可直接定位音频。";
  if (state.step === 2) return "先不要看原文，只凭刚才的听感标记听不懂的句子。";
  if (state.step === 3) return "点黄色“疑似”标记看拆解；不确定的标注可以反馈或关闭。";
  if (state.step === 4) return "每句先以 0.75× 慢听两遍，再自动切回 1.0× 原速一遍。";
  return "原文已遮住，逐句完整听完后才会记录为“听出来了”。";
}

function renderNowSentence() {
  const sentence = getSentence();
  if (isBlindStep()) {
    const focusIndices = getFocusIndices();
    const stepText = state.step === 5
      ? `遮原文复听 · 第 ${Math.max(1, focusIndices.indexOf(state.currentSentence) + 1)} / ${focusIndices.length} 句`
      : `S${String(state.currentSentence + 1).padStart(2, "0")} · ${formatTime(sentence.start)} — ${formatTime(sentence.end)}`;
    const copy = state.step === 5
      ? "听到句尾会暂停并自动打勾。先确认整句意思和声音都抓到了。"
      : state.step === 2
        ? "原文仍然隐藏。回到刚才没听清的那一句，把它标成卡点。"
        : "先完整听一遍，不暂停、不看原文，再完成左侧题目。";
    return `
      <div class="now-sentence">
        <div class="now-sentence-head"><span>${stepText}</span><span>${state.step === 5 ? "BLIND RECALL" : "BLIND LISTENING"}</span></div>
        <div class="now-sentence-text blind">
          <span class="blind-bars" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i></span>
          <span>${copy}</span>
        </div>
      </div>
    `;
  }

  return `
    <div class="now-sentence">
      <div class="now-sentence-head">
        <span>S${String(state.currentSentence + 1).padStart(2, "0")} · ${formatTime(sentence.start)} — ${formatTime(sentence.end)}</span>
        <span>${state.step === 4 ? "LOOP TARGET" : state.step === 3 ? "CURRENT SENTENCE" : "PLAYING"}</span>
      </div>
      <p class="now-sentence-text">${escapeHtml(sentence.text)}</p>
    </div>
  `;
}

function renderCenterSentenceList() {
  let indices;
  if (state.step === 4 || state.step === 5) {
    indices = getFocusIndices();
  } else {
    indices = state.sentences.map((_, index) => index);
  }

  return indices.map((index) => renderSentenceRow(index)).join("");
}

function renderSentenceRow(index) {
  const sentence = state.sentences[index];
  const active = state.currentSentence === index;
  const stuck = state.stuck.has(index);
  const blind = isBlindStep();
  const trained = state.trained.has(index);
  const listened = state.listened.has(index);
  const showStuckButton = state.step === 2 || state.step === 3;
  const status = state.step === 4 && trained
    ? '<span class="mini-status trained">已练完</span>'
    : state.step === 5 && listened
      ? '<span class="mini-status trained">已听出</span>'
      : stuck
        ? '<span class="mini-status stuck">卡点</span>'
        : "";

  let body;
  if (blind) {
    const copy = state.step === 5
      ? (listened ? "已完整复听一遍" : "原文已遮住 · 听完后自动记录")
      : state.step === 2
        ? "原文已隐藏 · 凭听感标记卡点"
        : "原文已隐藏 · 点击定位这一句";
    body = `<div class="sentence-text"><span class="blind-line"></span><span>${copy}</span></div>`;
  } else {
    body = `<p class="sentence-text">${renderSentenceText(sentence)}</p>`;
  }

  return `
    <article class="sentence-row ${active ? "active" : ""} ${stuck ? "stuck" : ""} ${blind ? "blind" : ""}"
      data-action="select-sentence" data-sentence="${index}" tabindex="0">
      <div class="sentence-row-top">
        <span class="sentence-id"><b>S${String(index + 1).padStart(2, "0")}</b> ${formatTime(sentence.start)} — ${formatTime(sentence.end)}</span>
        <span class="sentence-actions">
          ${status}
          ${showStuckButton ? `
            <button type="button" class="micro-btn ${stuck ? "active" : ""}" data-action="toggle-stuck" data-sentence="${index}">
              ${stuck ? "已标记" : "标记卡点"}
            </button>
          ` : ""}
        </span>
      </div>
      ${body}
    </article>
  `;
}

function renderSentenceText(sentence) {
  const tokens = tokenizeText(sentence.text);
  return tokens.map((token, tokenIndex) => {
    const cleaned = cleanWord(token);
    const hard = hasHardWord(token);
    const annotations = sentence.annotations.filter((annotation) => annotation.afterIndex === tokenIndex);
    const markers = annotations.map((annotation) => {
      const disabled = state.disabledAnnotations.has(annotation.uid);
      const feedback = state.annotationFeedback.has(annotation.uid);
      const active = state.selectedAnnotation === annotation.uid;
      return `<button type="button" class="liaison-marker ${active ? "active" : ""} ${disabled ? "disabled" : ""} ${feedback ? "feedback" : ""}"
        data-action="open-annotation" data-annotation="${annotation.uid}" data-sentence="${sentence.index}"
        title="疑似${escapeHtml(annotation.type)}：${escapeHtml(annotation.title)}" aria-label="疑似${escapeHtml(annotation.type)} ${escapeHtml(annotation.title)}">≈</button>`;
    }).join("");
    return `<span class="token ${hard ? "marked-word" : ""}">${escapeHtml(token)}</span>${markers}`;
  }).join(" ");
}

function renderRightPanel() {
  if (state.step === 1) renderRightStep1();
  else if (state.step === 2) renderRightStep2();
  else if (state.step === 3) renderRightStep3();
  else if (state.step === 4) renderRightStep4();
  else if (state.step === 5) renderRightStep5();
  else renderRightStep6();
}

function renderRightStep1() {
  const completed = state.questions.filter((question) => state.answers[question.id] != null).length;
  const total = state.questions.length;
  const items = state.questions.length
    ? state.questions.map((question, index) => `
        <div class="stuck-row ${state.answers[question.id] != null ? "marked" : ""}" style="cursor:default">
          <span class="num">Q${index + 1}</span>
          <div class="stuck-row-copy">
            <strong>${state.answers[question.id] != null ? `已选择 ${String.fromCharCode(65 + state.answers[question.id])}` : "等待作答"}</strong>
            <span>${escapeHtml(question.type || "理解题")}</span>
          </div>
          <span class="toggle-dot">${state.answers[question.id] != null ? icon("check", "sm") : ""}</span>
        </div>
      `).join("")
    : `
        <div class="stuck-row ${state.checked ? "marked" : ""}" style="cursor:default">
          <span class="num">听</span>
          <div class="stuck-row-copy"><strong>完整听一遍材料</strong><span>无题目模式下直接进入卡点定位</span></div>
          <span class="toggle-dot">${state.checked ? icon("check", "sm") : ""}</span>
        </div>
      `;

  rightPanelEl.innerHTML = `
    <div class="panel-header">
      <div>
        <p class="eyebrow">BLIND CHECKLIST</p>
        <h2 class="panel-title">盲听检查</h2>
        <p class="panel-description">第一遍只做一件事：按考试状态完整听，不暂停。</p>
      </div>
      <span class="soft-pill orange">${completed}/${total || 1}</span>
    </div>
    <div class="panel-scroll">
      ${renderProcessingStatus()}
      <div class="stuck-list">${items}</div>
      <div class="tip-box">
        <strong>先不要回头改答案</strong>
        即使只抓到几个词，也先完成选择。核对后再把“没听清”的句子标记出来，后面的步骤只练这些地方。
      </div>
      <div class="tip-box blue">
        <strong>连读标注统一写作“疑似”</strong>
        规则引擎对辅元连读、弱读和缩读覆盖更稳；闪音、失爆及高速叠加仍可能有误差。
      </div>
    </div>
  `;
}

function renderRightStep2() {
  const rows = state.sentences.map((sentence, index) => {
    const marked = state.stuck.has(index);
    const active = state.currentSentence === index;
    const answerEvidence = state.questions.some((question) => question.evidence === index && state.answers[question.id] !== question.answer);
    return `
      <button type="button" class="stuck-row ${marked ? "marked" : ""} ${active ? "active" : ""}"
        data-action="select-sentence" data-sentence="${index}">
        <span class="num">${String(index + 1).padStart(2, "0")}</span>
        <span class="stuck-row-copy">
          <strong>${marked ? (answerEvidence ? "错题依据句 · 已定位" : "已标记为卡点") : "这一句没听清？"}</strong>
          <span>${formatTime(sentence.start)} — ${formatTime(sentence.end)} · 点击试听</span>
        </span>
        <span class="toggle-dot" data-action="toggle-stuck" data-sentence="${index}">${marked ? icon("check", "sm") : ""}</span>
      </button>
    `;
  }).join("");

  rightPanelEl.innerHTML = `
    <div class="panel-header">
      <div>
        <p class="eyebrow">STUCK POINT MAP</p>
        <h2 class="panel-title">你卡在哪一句</h2>
        <p class="panel-description">不要贪多。只标记真正让你“停了一下”的句子。</p>
      </div>
      <span class="soft-pill orange">${state.stuck.size} 个卡点</span>
    </div>
    <div class="panel-scroll">
      ${renderProcessingStatus()}
      <div class="stuck-list">${rows}</div>
      <div class="tip-box ${state.stuck.size ? "green" : ""}">
        <strong>${state.stuck.size ? `已定位 ${state.stuck.size} 句` : "也可以不标记，直接进入原文"}</strong>
        答错题的依据句会自动加入卡点。六步都可以单独进入，这里的标记只决定后续循环和复听默认带上哪些句子。
      </div>
    </div>
    <div class="panel-footer">
      <button class="btn primary wide" type="button" data-action="next-from-step2">
        ${state.stuck.size ? `带着 ${state.stuck.size} 个卡点看原文` : "暂不标记，直接看原文"} ${icon("arrowRight")}
      </button>
    </div>
  `;
}

function renderRightStep3() {
  const sentence = getSentence();
  const vocabulary = sentence.vocab || [];
  const annotationCards = sentence.annotations.map((annotation) => {
    const uid = annotation.uid;
    const disabled = state.disabledAnnotations.has(uid);
    const feedback = state.annotationFeedback.has(uid);
    const active = state.selectedAnnotation === uid;
    return `
      <article class="annotation-card ${active ? "active" : ""} ${disabled ? "disabled" : ""}">
        <div class="annotation-top">
          <span class="annotation-title ${disabled ? "done" : ""}">${escapeHtml(annotation.title)}</span>
          <span class="annotation-type">疑似 · ${escapeHtml(annotation.type)}</span>
        </div>
        <p class="annotation-desc">${escapeHtml(annotation.desc)}</p>
        <div class="annotation-sound">${escapeHtml(annotation.sound)}</div>
        <div class="annotation-actions">
          <button class="micro-btn ${feedback ? "active" : ""}" type="button" data-action="feedback-annotation" data-annotation="${uid}">${feedback ? "已反馈：没听出来" : "没听出来"}</button>
          <button class="micro-btn" type="button" data-action="disable-annotation" data-annotation="${uid}">${disabled ? "恢复此标注" : "关闭此标注"}</button>
        </div>
      </article>
    `;
  }).join("");

  const syllables = sentence.syllables.map((syllable) => {
    const stressed = (sentence.stress || []).includes(syllable);
    return `<span class="syllable ${stressed ? "stress" : ""}">${escapeHtml(syllable)}</span>`;
  }).join("");

  const vocabMarkup = vocabulary.length
    ? vocabulary.map((item) => {
        const added = wordbookContains(item.word);
        return `
          <button type="button" class="vocab-chip ${added ? "added" : ""}" data-action="add-word" data-word="${escapeHtml(item.word)}" data-sentence="${sentence.index}">
            ${icon(added ? "check" : "plus", "sm")}
            <span><strong>${escapeHtml(item.word)}</strong><br /><small>${escapeHtml(item.ipa)}</small></span>
          </button>
        `;
      }).join("")
    : '<div class="empty-note">导入材料暂无词表候选。点击原文中的词条可在正式版中手动收词。</div>';

  rightPanelEl.innerHTML = `
    <div class="panel-header">
      <div>
        <p class="eyebrow">PRONUNCIATION LAB</p>
        <h2 class="panel-title">卡点句拆解</h2>
        <p class="panel-description">先看“你以为”和“实际念的”差在哪里，再回到音频验证。</p>
      </div>
      <button class="btn small" type="button" data-action="toggle-play">${icon(state.playing ? "pause" : "play", "sm")} ${state.playing ? "暂停" : "听本句"}</button>
    </div>
    <div class="panel-scroll">
      ${renderProcessingStatus()}
      <div class="detail-sentence">
        <div class="detail-sentence-meta">
          <span>S${String(sentence.index + 1).padStart(2, "0")}</span>
          <span class="detail-meta-actions">
            ${formatTime(sentence.start)} — ${formatTime(sentence.end)}
            ${state.material === "upload" ? `<button type="button" class="boundary-inline-btn" data-action="edit-sentence-boundary" data-sentence="${sentence.index}">${icon("edit", "sm")} 编辑句界</button>` : ""}
          </span>
        </div>
        <p>${escapeHtml(sentence.text)}</p>
      </div>

      ${renderSentenceDiagnosis(sentence.index, state.materialId)}

      <div class="layer-stack">
        <section class="layer-card">
          <div class="layer-head"><span>01 · 音标层</span><span>整句 IPA</span></div>
          <div class="layer-body"><div class="ipa-line">${escapeHtml(sentence.ipa)}</div></div>
        </section>

        <section class="layer-card">
          <div class="layer-head"><span>02 · 音节层</span><span>亮色为重读音节</span></div>
          <div class="layer-body"><div class="syllable-line">${syllables}</div></div>
        </section>

        <section class="layer-card">
          <div class="layer-head"><span>03 · 语音层</span><span>最容易听丢的位置</span></div>
          <div class="layer-body">
            <ul class="sound-points">${(sentence.soundPoints || []).map((point) => `<li>${escapeHtml(point)}</li>`).join("")}</ul>
          </div>
        </section>

        <section class="layer-card">
          <div class="layer-head"><span>04 · 对照层</span><span>脑中读音 vs 实际读音</span></div>
          <div class="layer-body">
            <div class="contrast-grid">
              <div class="contrast-row"><small>你以为听到的</small><span>${escapeHtml(sentence.contrast?.heard || "逐词清楚发音")}</span></div>
              <div class="contrast-row actual"><small>实际念的</small><span>${escapeHtml(sentence.contrast?.actual || "连读、弱读叠加后的真实语流")}</span></div>
            </div>
          </div>
        </section>
      </div>

      <div class="right-subsection">
        <h3 class="subsection-title">疑似连读 / 弱读 <span>${sentence.annotations.length} 处</span></h3>
        <div class="annotation-list">${annotationCards || '<div class="empty-note">这一句未检测到明显的连读或弱读位置。</div>'}</div>
      </div>

      <div class="right-subsection">
        <h3 class="subsection-title">标记不熟词 <span>收进本套生词本</span></h3>
        <div class="vocab-chips">${vocabMarkup}</div>
      </div>
    </div>
    <div class="panel-footer">
      <button class="btn lime wide" type="button" data-action="next-from-step3">
        ${icon("headphones")} 开始 0.75× 单句跟读
      </button>
    </div>
  `;
}

function renderRightStep4() {
  const sentence = getSentence();
  const progress = getPracticeProgress(sentence.index);
  const focusIndices = getFocusIndices();
  const trainedCount = focusIndices.filter((index) => state.trained.has(index)).length;
  const currentStage = progress.slow < 2 ? progress.slow : progress.normal >= 1 ? 3 : 2;
  const practiceSteps = [
    { label: "慢听 1", rate: "0.75×", done: progress.slow >= 1, index: 0 },
    { label: "慢听 2", rate: "0.75×", done: progress.slow >= 2, index: 1 },
    { label: "原速回听", rate: "1.00×", done: progress.normal >= 1, index: 2 }
  ].map((item) => `
    <div class="practice-step ${item.done ? "done" : item.index === currentStage && !state.trained.has(sentence.index) ? "current" : ""}">
      <b>${item.rate}</b><span>${item.label}${item.done ? " ✓" : ""}</span>
    </div>
  `).join("");

  const practiceRows = focusIndices.map((index) => {
    const item = getSentence(index);
    const p = getPracticeProgress(index);
    const done = state.trained.has(index);
    return `
      <button type="button" class="practice-row ${state.currentSentence === index ? "active" : ""} ${done ? "done" : ""}"
        data-action="select-sentence" data-sentence="${index}">
        <span class="practice-icon">${done ? icon("check", "sm") : icon("play", "sm")}</span>
        <span class="practice-copy">
          <strong>S${String(index + 1).padStart(2, "0")} ${done ? "循环完成" : "等待循环"}</strong>
          <small>慢听 ${Math.min(p.slow, 2)}/2 · 原速 ${Math.min(p.normal, 1)}/1</small>
        </span>
        ${icon("chevronRight", "sm")}
      </button>
    `;
  }).join("");

  rightPanelEl.innerHTML = `
    <div class="panel-header">
      <div>
        <p class="eyebrow">SHADOWING LOOP</p>
        <h2 class="panel-title">三遍循环跟读</h2>
        <p class="panel-description">每一遍都完整放完才会计数。慢听抓住声音，再用原速检验。</p>
      </div>
      <span class="soft-pill lime">${trainedCount}/${focusIndices.length} 已完成</span>
    </div>
    <div class="panel-scroll">
      <div class="loop-card">
        <div class="loop-top">
          <div>
            <strong style="display:block;font-size:12px;margin-bottom:3px">S${String(sentence.index + 1).padStart(2, "0")} · 当前循环</strong>
            <span style="font-size:9px;color:rgba(255,255,255,.55)">${state.speed <= 0.81 ? "慢速跟读阶段" : state.trained.has(sentence.index) ? "本句已完成" : "原速回听阶段"}</span>
          </div>
          <span class="loop-badge">${state.speed.toFixed(2)}×</span>
        </div>
        <div class="practice-steps">${practiceSteps}</div>
      </div>

      <h3 class="subsection-title">本次卡点队列 <span>点击切换句子</span></h3>
      <div class="practice-list">${practiceRows}</div>

      <div class="tip-box">
        <strong>慢听两遍后会自动回到 1.0×</strong>
        跟着音频开口读，模仿重拍和句尾衔接。某一句可以多放几遍，系统只按三个阶段记录完成度。
      </div>
    </div>
    <div class="panel-footer">
      <button class="btn primary wide" type="button" data-action="next-from-step4">
        ${trainedCount >= focusIndices.length ? "循环练完，继续遮原文复听" : "先完成跟读，或直接去复听"}
        ${icon("arrowRight")}
      </button>
    </div>
  `;
}

function renderRightStep5() {
  const stuckIndices = getFocusIndices();
  const doneCount = stuckIndices.filter((index) => state.listened.has(index)).length;
  const percentage = stuckIndices.length ? (doneCount / stuckIndices.length) * 100 : 0;
  const rows = stuckIndices.map((index) => {
    const sentence = getSentence(index);
    const listened = state.listened.has(index);
    const active = state.currentSentence === index;
    return `
      <article class="recall-row ${active ? "active" : ""} ${listened ? "listened" : ""}">
        <div class="recall-row-top">
          <strong>S${String(index + 1).padStart(2, "0")} · ${formatTime(sentence.start)}</strong>
          <span class="recall-state">${icon(listened ? "check" : "headphones", "sm")} ${listened ? "已完整听出" : "等待复听"}</span>
        </div>
        <div class="recall-actions">
          <button class="btn small ${listened ? "" : "lime"}" type="button" data-action="play-recall" data-sentence="${index}">
            ${icon(listened ? "refresh" : "play", "sm")} ${listened ? "再听一遍" : "遮住原文听"}
          </button>
        </div>
      </article>
    `;
  }).join("");

  rightPanelEl.innerHTML = `
    <div class="panel-header">
      <div>
        <p class="eyebrow">BLIND RECALL · 独立练习</p>
        <h2 class="panel-title">遮住原文，再听一遍</h2>
        <p class="panel-description">把这一项当作独立复听练习；是否继续，由你根据当前情况决定。</p>
      </div>
      <span class="soft-pill orange">自由选择</span>
    </div>
    <div class="panel-scroll">
      <div class="gate-label"><span>复听进度</span><span>${doneCount} / ${stuckIndices.length || 1}</span></div>
      <div class="gate-progress"><span style="width:${percentage}%"></span></div>
      <div class="recall-list">${rows}</div>
      <div class="tip-box green">
        <strong>这次不再看字幕</strong>
        如果某句还是只能抓到碎片，点“再听一遍”，或切到第 4 步多循环一轮。也可以随时从顶部直接进入复盘卡。
      </div>
    </div>
    <div class="panel-footer">
      <button class="btn primary wide" type="button" data-action="finish-session">
        ${icon("finish")} ${doneCount >= stuckIndices.length && stuckIndices.length > 0 ? "本项完成 · 生成复盘卡" : "带着当前进度生成复盘卡"}
      </button>
    </div>
  `;
}

function renderRightStep6() {
  const storageLabel = backendOnline ? "由后端保存" : "浏览器本机保存";
  rightPanelEl.innerHTML = `
    <div class="panel-header">
      <div>
        <p class="eyebrow">TAKE IT WITH YOU</p>
        <h2 class="panel-title">把复盘卡存下来</h2>
        <p class="panel-description">导出成图片，第二天通勤时只重听最难的句子。</p>
      </div>
      <span class="soft-pill lime">${backendOnline ? "后端已记录" : "本机已记录"}</span>
    </div>
    <div class="panel-scroll">
      <button class="btn lime wide" type="button" data-action="export-recap">${icon("download")} 导出复盘卡 PNG</button>
      <div class="tip-box green" style="margin-top:10px">
        <strong>复盘卡已保存 · ${storageLabel}</strong>
        记录包含当前用时、卡点句、错题替换关系和最难的三句话，可在顶部“复盘记录”里再次查看。
      </div>

      <div class="right-subsection">
        <h3 class="subsection-title">接下来这样做 <span>3 分钟</span></h3>
        <div class="stuck-list">
          <div class="stuck-row" style="cursor:default"><span class="num">1</span><span class="stuck-row-copy"><strong>先不看原文，再听最难的句子</strong><span>确认这次是真的听出来了</span></span></div>
          <div class="stuck-row" style="cursor:default"><span class="num">2</span><span class="stuck-row-copy"><strong>打开生词本，重听本套生词句</strong><span>单词必须和声音一起记</span></span></div>
          <div class="stuck-row" style="cursor:default"><span class="num">3</span><span class="stuck-row-copy"><strong>睡前回看一次同义替换</strong><span>建立听到信号词就警觉的条件反射</span></span></div>
        </div>
      </div>

      <div class="right-subsection">
        <h3 class="subsection-title">继续操作</h3>
        <div style="display:flex;gap:7px;flex-wrap:wrap">
          <button class="btn small lime" type="button" data-action="open-profile">${icon("target", "sm")} 查看能力画像</button>
          <button class="btn small" type="button" data-action="open-wordbook">${icon("book", "sm")} 打开生词本</button>
          <button class="btn small" type="button" data-action="reset-session">${icon("refresh", "sm")} 重练本套题</button>
        </div>
      </div>
    </div>
    <div class="panel-footer">
      <button class="btn primary wide" type="button" data-action="export-recap">${icon("download")} 保存复盘卡图片</button>
    </div>
  `;
}

function getHardestSentences() {
  const indices = getStuckIndices();
  const fallback = state.sentences.map((_, index) => index);
  return (indices.length ? indices : fallback).slice(0, 3);
}

function getAllReplacements() {
  return state.questions.flatMap((question) =>
    question.replacements.map((item) => ({
      ...item,
      questionStem: question.stem,
      evidence: question.evidence
    }))
  );
}

function renderRecapStage() {
  const elapsed = state.elapsed || Math.floor((Date.now() - state.startedAt) / 1000);
  const correct = questionCorrectCount();
  const total = state.questions.length;
  const accuracy = total ? `${Math.round((correct / total) * 100)}%` : "—";
  const replacements = getAllReplacements().slice(0, 4);
  const hardIndices = getHardestSentences();

  const replacementMarkup = replacements.length
    ? replacements.map((item) => `
        <button type="button" class="replacement-pair" style="width:100%;text-align:left;cursor:pointer" data-action="jump-evidence" data-sentence="${item.evidence}">
          <small>${escapeHtml(item.kind)} · 点击回到依据句</small>
          <div class="replacement-line"><span>${escapeHtml(item.from)}</span><span class="arrow">→</span><span class="target">${escapeHtml(item.to)}</span></div>
        </button>
      `).join("")
    : '<div class="empty-note">这份材料没有附带题目，因此没有同义替换清单。</div>';

  const hardestMarkup = hardIndices.map((index, order) => {
    const sentence = getSentence(index);
    return `
      <button type="button" class="hardest-item" style="width:100%;text-align:left" data-action="replay-sentence" data-sentence="${index}">
        <div class="hardest-meta"><span>#${order + 1} · S${String(index + 1).padStart(2, "0")}</span><span>${sentence.annotations.length} 处疑似音变 · 点击重听</span></div>
        <p>${escapeHtml(sentence.text)}</p>
      </button>
    `;
  }).join("");

  centerStageEl.innerHTML = `
    <section class="recap-hero">
      <p class="recap-kicker">TINGDIAN · SESSION RECAP</p>
      <h1>把听不出来的地方，<br />真正听出来。</h1>
      <p>六项能力可以按你的情况自由组合。下次不必把整段从头听十遍，只回到今天卡住的句子。</p>
      <div class="recap-stats">
        <div class="recap-stat"><strong>${formatTime(elapsed)}</strong><span>本次用时</span></div>
        <div class="recap-stat"><strong>${state.stuck.size}</strong><span>定位卡点句</span></div>
        <div class="recap-stat"><strong>${state.wordbook.length}</strong><span>本套生词</span></div>
        <div class="recap-stat"><strong>${accuracy}</strong><span>盲听正确率</span></div>
      </div>
    </section>

    <section class="recap-body">
      <div class="recap-body-head">
        <h2>本次带走的三样东西</h2>
        <span class="soft-pill dark">${escapeHtml(state.title)}</span>
      </div>
      <div class="recap-columns">
        <div class="recap-block">
          <h3 class="recap-block-title">01 / 考点词与同义替换</h3>
          <div class="replacement-list">${replacementMarkup}</div>
        </div>
        <div class="recap-block">
          <h3 class="recap-block-title">02 / 最难的三句话</h3>
          <div class="hardest-list">${hardestMarkup}</div>
        </div>
      </div>
    </section>

    <section class="recap-body" style="padding:14px 16px">
      <div style="display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap">
        <div style="display:flex;align-items:center;gap:9px">
          <span class="soft-pill lime">${icon("headphones", "sm")} 下一步：重听本套生词句</span>
          <span class="panel-description" style="margin:0">生词离开语境就只剩单词表，每条都保留了原句和声音。</span>
        </div>
        <button class="btn small" type="button" data-action="open-wordbook">${icon("book", "sm")} 查看 ${state.wordbook.length} 个词</button>
      </div>
    </section>
  `;
}

function getPracticeProgress(index) {
  return state.practice[index] || { slow: 0, normal: 0 };
}

function ensurePracticeProgress(index) {
  if (!state.practice[index]) state.practice[index] = { slow: 0, normal: 0 };
  return state.practice[index];
}

function getAbRange() {
  if (state.abA == null || state.abB == null) return null;
  if (state.abB <= state.abA + 0.15) return null;
  return { start: state.abA, end: state.abB };
}

function audioLoop() {
  if (!state) {
    requestAnimationFrame(audioLoop);
    return;
  }
  const currentTime = Number.isFinite(audio.currentTime) ? audio.currentTime : 0;

  if (state.mode === "exam") {
    if (!audio.paused && state.examStarted && !state.examAudioFinished) {
      const duration = Math.min(state.duration || Infinity, audio.duration || state.duration || Infinity);
      if (Number.isFinite(duration) && currentTime >= duration - 0.04) {
        completeExamGroupAudio();
        requestAnimationFrame(audioLoop);
        return;
      }
    }
    syncExamPlaybackUI(audio.currentTime || 0);
    requestAnimationFrame(audioLoop);
    return;
  }

  if (!audio.paused) {
    const range = getAbRange();
    if (range && currentTime >= range.end) {
      audio.currentTime = range.start;
    } else if (state.step === 1) {
      syncSentenceFromAudio(currentTime);
    } else if (state.step >= 2 && state.step <= 5) {
      const sentence = getSentence();
      if (currentTime >= sentence.end - 0.03) {
        if (state.step === 5) {
          completeRecall(sentence.index);
        } else if (state.loop || state.step === 4) {
          audio.currentTime = sentence.start;
          if (state.step === 4) completePracticeLoop(sentence.index);
        } else {
          audio.pause();
          audio.currentTime = sentence.start;
        }
      }
    }
  }

  syncPlaybackUI(audio.currentTime || 0);
  requestAnimationFrame(audioLoop);
}

function syncSentenceFromAudio(currentTime) {
  const index = state.sentences.findIndex((sentence) => currentTime >= sentence.start && currentTime < sentence.end);
  if (index >= 0 && index !== lastSentenceAt) {
    lastSentenceAt = index;
    state.currentSentence = index;
    renderAll({ preserveScroll: true });
  }
}

function syncPlaybackUI(currentTime) {
  const duration = state.duration || audio.duration || 1;
  const progress = Math.max(0, Math.min(1, currentTime / duration));
  const playhead = document.getElementById("wavePlayhead");
  const timeCurrent = document.getElementById("timeCurrent");
  const waveform = document.getElementById("waveform");
  const range = getAbRange();
  if (playhead) playhead.style.left = `${progress * 100}%`;
  if (timeCurrent) timeCurrent.textContent = formatTime(currentTime);
  if (waveform) waveform.setAttribute("aria-valuenow", String(Math.round(currentTime)));

  document.querySelectorAll(".wave-bar").forEach((bar, index) => {
    const barProgress = (index + 0.5) / WAVE_BAR_COUNT;
    const barTime = barProgress * duration;
    bar.classList.toggle("played", barProgress <= progress);
    bar.classList.toggle("in-range", Boolean(range && barTime >= range.start && barTime <= range.end));
  });
}

function updatePlayButtonUI() {
  const button = document.getElementById("playButton");
  if (button) {
    button.innerHTML = icon(state.playing ? "pause" : "play", "lg");
    button.setAttribute("aria-label", state.playing ? "暂停" : "播放");
  }
  const liveDot = document.getElementById("liveDot");
  if (liveDot) liveDot.classList.toggle("playing", state.playing);
}

function handleDocumentClick(event) {
  const target = event.target instanceof Element ? event.target : null;
  if (!target) return;

  if (target.classList.contains("modal-backdrop")) {
    closeModal();
    return;
  }

  const actionEl = target.closest("[data-action]");
  if (!actionEl) {
    if (target.closest("#waveform")) seekFromWaveform(event);
    return;
  }

  const action = actionEl.dataset.action;
  if (action !== "toggle-stuck" && action !== "select-option" && actionEl.disabled) return;

  switch (action) {
    case "go-step":
      goToStep(Number(actionEl.dataset.step));
      break;
    case "select-option":
      selectOption(actionEl.dataset.question, Number(actionEl.dataset.option));
      break;
    case "grade-next":
      gradeAndNext();
      break;
    case "next-from-step2":
      nextFromStep2();
      break;
    case "next-from-step3":
      nextFromStep3();
      break;
    case "next-from-step4":
      nextFromStep4();
      break;
    case "finish-session":
      finishSession();
      break;
    case "toggle-stuck":
      event.stopPropagation();
      toggleStuck(Number(actionEl.dataset.sentence));
      break;
    case "select-sentence":
      selectSentence(Number(actionEl.dataset.sentence));
      break;
    case "jump-evidence":
      jumpToEvidence(Number(actionEl.dataset.sentence));
      break;
    case "replay-sentence":
      replaySentence(Number(actionEl.dataset.sentence));
      break;
    case "toggle-play":
      togglePlay();
      break;
    case "prev-sentence":
      moveSentence(-1);
      break;
    case "next-sentence":
      moveSentence(1);
      break;
    case "toggle-loop":
      toggleLoop();
      break;
    case "speed-down":
      setSpeed(state.speed - 0.05);
      break;
    case "speed-up":
      setSpeed(state.speed + 0.05);
      break;
    case "set-a":
      setAbPoint("A");
      break;
    case "set-b":
      setAbPoint("B");
      break;
    case "clear-ab":
      clearAb();
      break;
    case "open-annotation":
      openAnnotation(actionEl.dataset.annotation, Number(actionEl.dataset.sentence));
      break;
    case "feedback-annotation":
      toggleAnnotationFeedback(actionEl.dataset.annotation);
      break;
    case "disable-annotation":
      toggleAnnotationDisabled(actionEl.dataset.annotation);
      break;
    case "add-word":
      addWord(actionEl.dataset.word, Number(actionEl.dataset.sentence));
      break;
    case "play-recall":
      playRecall(Number(actionEl.dataset.sentence));
      break;
    case "export-recap":
      exportRecapImage();
      break;
    case "open-wordbook":
      openWordbookModal();
      break;
    case "close-modal":
      closeModal();
      break;
    case "dismiss-baseline":
      dismissBaselinePrompt();
      break;
    case "start-assessment":
      startAssessment(actionEl.dataset.phase || "pre");
      break;
    case "assessment-play-audio":
      playAssessmentAudio(Number(actionEl.dataset.groupIndex));
      break;
    case "assessment-answer":
      selectAssessmentAnswer(actionEl.dataset.key, Number(actionEl.dataset.option));
      break;
    case "assessment-submit":
      submitAssessment();
      break;
    case "open-material-library":
      openMaterialLibraryModal();
      break;
    case "set-mode":
      setTrainingMode(actionEl.dataset.mode);
      break;
    case "set-library-tab":
      libraryTab = actionEl.dataset.tab === "materials" ? "materials" : "papers";
      renderMaterialLibraryModal();
      break;
    case "set-library-filter":
      libraryFilter = actionEl.dataset.filter || "all";
      renderMaterialLibraryModal();
      break;
    case "choose-material":
      chooseMaterial(actionEl.dataset.materialId);
      break;
    case "choose-paper":
      choosePaper(actionEl.dataset.paperId);
      break;
    case "exam-answer":
      selectExamAnswer(
        Number(actionEl.dataset.groupIndex),
        Number(actionEl.dataset.questionIndex),
        Number(actionEl.dataset.option)
      );
      break;
    case "exam-jump-group":
      scrollToExamGroup(Number(actionEl.dataset.groupIndex));
      break;
    case "exam-jump-question":
      scrollToExamQuestion(Number(actionEl.dataset.questionNumber));
      break;
    case "exam-start":
      startExamPlayback();
      break;
    case "exam-submit":
      submitExam(false);
      break;
    case "exam-restart":
      if (state.paperData || activePaper) applyPaperToSession(state.paperData || activePaper);
      break;
    case "open-import-modal":
      openImportModal();
      break;
    case "delete-material":
      deleteUploadedMaterial(actionEl.dataset.materialId);
      break;
    case "import-submit":
      submitImport();
      break;
    case "reset-session":
      resetSession();
      break;
    case "wordbook-replay":
      replayWordSentence(Number(actionEl.dataset.sentence));
      break;
    case "remove-word":
      removeWord(actionEl.dataset.wordId);
      break;
    case "reprocess-material":
      reprocessCurrentMaterial();
      break;
    case "edit-sentence-boundary":
      openSentenceBoundaryEditor(Number(actionEl.dataset.sentence));
      break;
    case "save-boundary":
      saveSentenceBoundary(Number(actionEl.dataset.sentence));
      break;
    case "follow-diagnosis":
      followDiagnosisStep(Number(actionEl.dataset.step), Number(actionEl.dataset.sentence), actionEl.dataset.groupId);
      break;
    case "diagnosis-feedback":
      recordDiagnosisFeedback(actionEl.dataset.diagnosisKey, actionEl.dataset.result);
      break;
    case "open-profile":
      openProfileModal();
      break;
    case "profile-open-recommendation":
      openProfileRecommendation(actionEl.dataset.kind, actionEl.dataset.materialId, Number(actionEl.dataset.targetStep));
      break;
    case "profile-today-task":
      openProfileTodayTask(
        actionEl.dataset.kind,
        actionEl.dataset.materialId,
        Number(actionEl.dataset.step),
        actionEl.dataset.sentence
      );
      break;
    case "edit-plan-settings":
      openPlanSettingsModal();
      break;
    case "save-plan-settings":
      savePlanSettings();
      break;
    case "review-open":
      openReviewCard(actionEl.dataset.materialId, Number(actionEl.dataset.sentence));
      break;
    case "review-mark":
      markReviewCard(actionEl.dataset.cardId, actionEl.dataset.result);
      break;
    default:
      break;
  }
}

function handlePointerDown(event) {
  const target = event.target instanceof Element ? event.target.closest('[data-action="slow"]') : null;
  if (!target) return;
  slowRestoreSpeed = state.speed;
  target.classList.add("slowing");
  audio.playbackRate = 0.5;
  if (audio.paused) audio.play().catch(() => {});
  showToast("0.5× 慢放中，松开恢复原速度");
}

function handlePointerUp() {
  if (slowRestoreSpeed == null) return;
  audio.playbackRate = state.speed || slowRestoreSpeed;
  slowRestoreSpeed = null;
  document.querySelectorAll('[data-action="slow"]').forEach((button) => button.classList.remove("slowing"));
}

function selectOption(questionId, optionIndex) {
  if (state.step !== 1) return;
  state.answers[questionId] = optionIndex;
  renderAll({ preserveScroll: true });
}

function selectExamAnswer(groupIndex, questionIndex, optionIndex) {
  if (state.mode !== "exam" || state.examSubmitted || !state.paperData) return;
  const group = state.paperData.groups[groupIndex];
  const question = group?.questions?.[questionIndex];
  if (!question) return;
  const key = `${group.id}:${question.number ?? questionIndex}`;
  state.examAnswers[key] = optionIndex;
  renderAll({ preserveScroll: true });
}

async function followDiagnosisStep(step, sentenceIndex, groupId) {
  const targetStep = Math.max(1, Math.min(6, Number(step) || 3));
  const evidenceIndex = Math.max(0, Number(sentenceIndex) || 0);
  audio.pause();
  if (state.mode === "exam" && state.paperData) {
    const group = state.paperData.groups.find((item) => item.id === groupId);
    if (group) {
      applyMaterialToSession({
        ...group,
        source: "library",
        tag: `${state.paperData.exam_label || state.paperData.exam} · 错因专项`
      });
    }
  } else if (groupId && groupId !== state.materialId) {
    await chooseMaterial(groupId);
  }
  if (!state.sentences[evidenceIndex]) {
    showToast("找不到对应的证据句");
    return;
  }
  state.currentSentence = evidenceIndex;
  state.stuck.add(evidenceIndex);
  if (state.step === targetStep) {
    renderAll({ resetScroll: true });
  } else {
    goToStep(targetStep);
  }
  if (targetStep === 4 || targetStep === 5) {
    state.currentSentence = evidenceIndex;
    audio.currentTime = getSentence(evidenceIndex).start;
    renderAll({ preserveScroll: true });
  }
}

function gradeAndNext() {
  if (state.step !== 1) return;
  const firstGrade = !state.checked;
  state.checked = true;
  if (firstGrade) state.diagnoses = {};
  const wrongQuestions = [];
  state.questions.forEach((question, questionIndex) => {
    const selected = state.answers[question.id];
    if (selected != null) {
      const correct = selected === question.answer;
      if (firstGrade) {
        trackEvent("answer", {
          materialId: state.paperId || state.materialId,
          groupId: state.materialId,
          paperId: state.paperId || null,
          step: 1,
          questionId: question.id,
          questionNumber: question.number ?? questionIndex + 1,
          questionType: question.type || question.question_type || "",
          dimension: questionDimension(question),
          selected,
          answer: question.answer,
          correct,
          stem: question.stem,
          options: question.options,
          evidence: question.evidence,
          evidenceText: getSentence(question.evidence)?.text || ""
        });
      }
      if (!correct) {
        wrongQuestions.push({ question, questionIndex, selected });
      }
    }
    if (selected != null && selected !== question.answer) {
      state.stuck.add(question.evidence);
    }
  });
  goToStep(2);
  if (firstGrade) {
    wrongQuestions.forEach(({ question, questionIndex, selected }) => {
      requestDiagnosis({
        groupId: state.materialId,
        materialId: state.paperId || state.materialId,
        paperId: state.paperId || null,
        question,
        selected,
        questionNumber: question.number ?? questionIndex + 1
      });
    });
    setTimeout(refreshProfileBadge, 1000);
  }
}

function nextFromStep2() {
  if (state.step !== 2) return;
  state.currentSentence = getFocusIndices()[0] ?? state.currentSentence;
  goToStep(3);
}

function nextFromStep3() {
  if (state.step !== 3) return;
  const firstUntrained = getFocusIndices().find((index) => !state.trained.has(index));
  if (firstUntrained != null) state.currentSentence = firstUntrained;
  goToStep(4);
}

function nextFromStep4() {
  if (state.step !== 4) return;
  state.currentSentence = getFocusIndices()[0] ?? state.currentSentence;
  goToStep(5);
}

function finishSession() {
  if (state.step !== 5) return;
  goToStep(6);
}

function goToStep(targetStep) {
  if (!Number.isFinite(targetStep) || targetStep < 1 || targetStep > 6) return;
  if (targetStep === state.step) return;

  const previousStep = state.step;
  audio.pause();
  if (state.step === 6 && targetStep !== 6) {
    state.recapSaved = false;
    state.finishedAt = null;
  }
  state.step = targetStep;
  state.maxStep = Math.max(state.maxStep, targetStep);
  state.visited.add(targetStep);
  trackEvent("step_enter", {
    materialId: state.paperId || state.materialId,
    groupId: state.materialId,
    paperId: state.paperId || null,
    step: targetStep,
    action: `from_${previousStep}`
  });
  state.selectedAnnotation = null;
  state.abA = null;
  state.abB = null;

  if (targetStep === 1) {
    state.loop = false;
    state.speed = 1;
    audio.currentTime = 0;
  } else if (targetStep === 2) {
    state.loop = false;
    state.speed = 1;
    if (state.stuck.size) state.currentSentence = getStuckIndices()[0];
    audio.currentTime = getSentence().start;
  } else if (targetStep === 3) {
    state.loop = true;
    state.speed = 1;
    if (state.stuck.size && !state.stuck.has(state.currentSentence)) state.currentSentence = getStuckIndices()[0];
    audio.currentTime = getSentence().start;
  } else if (targetStep === 4) {
    state.loop = true;
    if (state.stuck.size && !state.stuck.has(state.currentSentence)) state.currentSentence = getStuckIndices()[0];
    const progress = ensurePracticeProgress(state.currentSentence);
    state.speed = progress.slow >= 2 ? 1 : 0.75;
    audio.currentTime = getSentence().start;
  } else if (targetStep === 5) {
    state.loop = false;
    state.speed = 1;
    if (state.stuck.size && !state.stuck.has(state.currentSentence)) state.currentSentence = getStuckIndices()[0];
    audio.currentTime = getSentence().start;
  } else if (targetStep === 6) {
    state.loop = false;
    state.speed = 1;
    state.elapsed = Math.floor((Date.now() - state.startedAt) / 1000);
    state.finishedAt = new Date().toISOString();
  }
  audio.playbackRate = state.speed;
  renderAll({ resetScroll: true });
  if (targetStep === 6) {
    saveRecapToHistory();
    trackEvent("recap_generated", {
      materialId: state.paperId || state.materialId,
      groupId: state.materialId,
      paperId: state.paperId || null,
      step: 6,
      action: "generate"
    });
    showToast("复盘卡已生成");
  }
}

function toggleStuck(index) {
  if (!state.sentences[index]) return;
  const action = state.stuck.has(index) ? "remove" : "add";
  if (state.stuck.has(index)) {
    state.stuck.delete(index);
    state.trained.delete(index);
    state.listened.delete(index);
    if (state.currentSentence === index) {
      state.currentSentence = getStuckIndices()[0] ?? index;
      audio.currentTime = getSentence().start;
    }
    showToast("已取消这个卡点");
  } else {
    state.stuck.add(index);
    state.currentSentence = index;
    audio.currentTime = state.sentences[index].start;
    showToast("已标记为卡点句");
  }
  trackEvent("stuck", {
    materialId: state.paperId || state.materialId,
    groupId: state.materialId,
    paperId: state.paperId || null,
    sentenceIndex: index,
    sentenceText: state.sentences[index].text,
    action
  });
  if (action === "add") requestSentenceDiagnosis(index);
  renderAll({ preserveScroll: true });
}

function selectSentence(index) {
  if (!state.sentences[index]) return;
  const wasPlaying = !audio.paused;
  state.currentSentence = index;
  state.selectedAnnotation = null;
  const sentence = getSentence(index);
  audio.currentTime = sentence.start;
  if (state.step === 4) {
    const progress = ensurePracticeProgress(index);
    state.speed = progress.slow >= 2 ? 1 : 0.75;
    state.loop = true;
  }
  audio.playbackRate = state.speed;
  renderAll({ preserveScroll: true });
  if (wasPlaying) audio.play().catch(() => {});
}

function jumpToEvidence(index) {
  if (!state.sentences[index]) return;
  state.currentSentence = index;
  if (state.maxStep < 3) {
    state.stuck.add(index);
  } else {
    state.step = 3;
    state.maxStep = Math.max(state.maxStep, 3);
    state.loop = true;
    state.speed = 1;
  }
  audio.pause();
  audio.currentTime = getSentence(index).start;
  audio.playbackRate = state.speed;
  renderAll({ resetScroll: true });
}

function replaySentence(index) {
  selectSentence(index);
  state.step = 4;
  const progress = ensurePracticeProgress(index);
  state.speed = progress.slow >= 2 ? 1 : 0.75;
  state.loop = true;
  audio.currentTime = getSentence(index).start;
  audio.playbackRate = state.speed;
  renderAll({ resetScroll: true });
  audio.play().catch(() => {});
}

function moveSentence(delta) {
  let candidates;
  if (state.step === 4 || state.step === 5) candidates = getFocusIndices();
  else candidates = state.sentences.map((_, index) => index);
  if (!candidates.length) candidates = [0];
  const currentPos = Math.max(0, candidates.indexOf(state.currentSentence));
  const nextPos = (currentPos + delta + candidates.length) % candidates.length;
  selectSentence(candidates[nextPos]);
}

function togglePlay() {
  if (state.mode === "exam") {
    if (!state.examStarted) startExamPlayback();
    else showToast("考场模拟开始后音频连续播放，不能暂停或回退");
    return;
  }
  if (state.step === 6) return;
  if (!audio.paused) {
    audio.pause();
    return;
  }
  const sentence = getSentence();
  const range = getAbRange();
  if (range) {
    if (audio.currentTime < range.start || audio.currentTime >= range.end) audio.currentTime = range.start;
  } else if (state.step >= 2) {
    if (audio.currentTime < sentence.start || audio.currentTime >= sentence.end - 0.04) {
      audio.currentTime = sentence.start;
    }
  } else if (audio.currentTime >= (state.duration || audio.duration || Infinity) - 0.05) {
    audio.currentTime = 0;
  }
  audio.playbackRate = slowRestoreSpeed ?? state.speed;
  audio.play().catch(() => showToast("音频暂时无法播放，请检查文件或用本地服务器打开页面"));
}

function toggleLoop() {
  if (state.step === 4) {
    showToast("跟读模式保持单句循环，完成后可从顶部自由切换到任意步骤");
    return;
  }
  state.loop = !state.loop;
  renderAll({ preserveScroll: true });
  showToast(state.loop ? "已开启单句循环" : "已关闭单句循环");
}

function setSpeed(nextSpeed) {
  const clamped = Math.max(0.6, Math.min(1.25, Math.round(nextSpeed * 20) / 20));
  state.speed = clamped;
  audio.playbackRate = clamped;
  const speedValue = document.getElementById("speedValue");
  const speedPill = document.getElementById("speedPill");
  if (speedValue) speedValue.textContent = `${clamped.toFixed(2)}×`;
  if (speedPill) speedPill.textContent = `${clamped.toFixed(2)}×`;
  if (state.step === 4) renderRightPanel();
}

function setAbPoint(point) {
  const time = Math.round((audio.currentTime || 0) * 100) / 100;
  if (point === "A") {
    state.abA = time;
    if (state.abB != null && state.abB <= time) state.abB = null;
    showToast(`A 点已设在 ${formatTime(time, true)}`);
  } else {
    state.abB = time;
    if (state.abA != null && state.abB <= state.abA + 0.15) {
      state.abB = null;
      showToast("B 点需要晚于 A 点至少 0.15 秒");
    } else {
      showToast(`B 点已设在 ${formatTime(time, true)}`);
    }
  }
  renderCenterStage();
}

function clearAb() {
  state.abA = null;
  state.abB = null;
  renderCenterStage();
  showToast("已清除 A/B 打点");
}

function seekFromWaveform(event) {
  const waveform = document.getElementById("waveform");
  if (!waveform) return;
  const rect = waveform.getBoundingClientRect();
  const ratio = Math.max(0, Math.min(1, (event.clientX - rect.left) / rect.width));
  const target = ratio * (state.duration || audio.duration || 0);
  audio.currentTime = target;
  if (state.step === 1) {
    const index = state.sentences.findIndex((sentence) => target >= sentence.start && target < sentence.end);
    if (index >= 0) state.currentSentence = index;
  }
  if (state.step === 4 || state.step === 5) {
    const sentence = getSentence();
    audio.currentTime = Math.max(sentence.start, Math.min(sentence.end - 0.05, target));
  }
  renderAll({ preserveScroll: true });
}

function completePracticeLoop(index) {
  const progress = ensurePracticeProgress(index);
  const usedSpeed = state.speed;
  let message = "";
  if (usedSpeed <= 0.81) {
    if (progress.slow < 2) progress.slow += 1;
    if (progress.slow >= 2) {
      state.speed = 1;
      audio.playbackRate = 1;
      message = "慢听两遍完成，已自动切回 1.0× 原速";
    } else {
      message = `慢听 ${progress.slow}/2，再跟读一遍`;
    }
  } else if (usedSpeed >= 0.99) {
    if (progress.slow < 2) {
      message = "先用 0.75× 慢听两遍，原速回听才会计入";
    } else if (progress.normal < 1) {
      progress.normal = 1;
      message = "原速回听完成，本句已练完";
    }
  } else {
    message = "请使用 0.75× 慢听或 1.0× 原速完成循环";
  }

  if (progress.slow >= 2 && progress.normal >= 1 && !state.trained.has(index)) {
    state.trained.add(index);
  }
  trackEvent("shadow", {
    materialId: state.paperId || state.materialId,
    groupId: state.materialId,
    paperId: state.paperId || null,
    sentenceIndex: index,
    sentenceText: getSentence(index).text,
    stage: usedSpeed <= 0.81 ? "slow" : usedSpeed >= 0.99 ? "normal" : "other",
    speed: usedSpeed,
    action: "loop_complete"
  });
  if (message) showToast(message);
  renderAll({ preserveScroll: true });
}

function completeRecall(index) {
  audio.pause();
  const wasNew = !state.listened.has(index);
  state.listened.add(index);
  trackEvent("relisten", {
    materialId: state.paperId || state.materialId,
    groupId: state.materialId,
    paperId: state.paperId || null,
    sentenceIndex: index,
    sentenceText: getSentence(index).text,
    action: "complete",
    result: wasNew ? "new" : "repeat"
  });
  const unanswered = getFocusIndices().find((candidate) => !state.listened.has(candidate));
  if (unanswered != null) {
    state.currentSentence = unanswered;
    audio.currentTime = getSentence(unanswered).start;
    if (wasNew) showToast(`S${String(index + 1).padStart(2, "0")} 已完整听出，下一句已就绪`);
  } else {
    audio.currentTime = getSentence(index).start;
    showToast("当前队列已完成遮原文复听");
  }
  renderAll({ preserveScroll: true });
}

function playRecall(index) {
  if (!getFocusIndices().includes(index)) return;
  state.step = 5;
  state.loop = false;
  state.speed = 1;
  state.currentSentence = index;
  state.abA = null;
  state.abB = null;
  audio.pause();
  audio.currentTime = getSentence(index).start;
  audio.playbackRate = 1;
  renderAll({ preserveScroll: true });
  audio.play().catch(() => showToast("音频无法播放，请重新选择音频文件"));
}

function openAnnotation(uid, sentenceIndex) {
  if (state.currentSentence !== sentenceIndex) state.currentSentence = sentenceIndex;
  state.selectedAnnotation = state.selectedAnnotation === uid ? null : uid;
  renderAll({ preserveScroll: true });
  if (state.selectedAnnotation) {
    requestAnimationFrame(() => {
      const activeCard = rightPanelEl.querySelector(".annotation-card.active");
      if (activeCard) activeCard.scrollIntoView({ behavior: "smooth", block: "center" });
    });
  }
}

function toggleAnnotationFeedback(uid) {
  if (state.annotationFeedback.has(uid)) state.annotationFeedback.delete(uid);
  else {
    state.annotationFeedback.add(uid);
    state.disabledAnnotations.delete(uid);
    trackEvent("annotation_feedback", {
      materialId: state.paperId || state.materialId,
      groupId: state.materialId,
      paperId: state.paperId || null,
      sentenceIndex: state.currentSentence,
      sentenceText: getSentence().text,
      annotationUid: uid,
      action: "add"
    });
    showToast("已记录“没听出来”，这条标注会保留在复盘里");
  }
  renderAll({ preserveScroll: true });
}

function toggleAnnotationDisabled(uid) {
  if (state.disabledAnnotations.has(uid)) {
    state.disabledAnnotations.delete(uid);
    showToast("已恢复这条疑似标注");
  } else {
    state.disabledAnnotations.add(uid);
    showToast("已关闭这条标注，不再作为本次重点");
  }
  renderAll({ preserveScroll: true });
}

function findVocabulary(word) {
  const key = wordKey(word);
  for (const sentence of state.sentences) {
    const found = (sentence.vocab || []).find((item) => wordKey(item.word) === key);
    if (found) return found;
  }
  return null;
}

function addWord(word, sentenceIndex) {
  if (wordbookContains(word)) {
    showToast("这个词已经在本次生词本里了");
    return;
  }
  const info = findVocabulary(word) || {
    word,
    ipa: "音标待补充",
    meaning: "自定义收录词条"
  };
  state.wordbook.push({
    id: wordKey(word),
    word: info.word,
    ipa: info.ipa,
    meaning: info.meaning,
    sentenceIndex,
    reason: "手动标记 · 不熟词"
  });
  trackEvent("word_add", {
    materialId: state.paperId || state.materialId,
    groupId: state.materialId,
    paperId: state.paperId || null,
    sentenceIndex,
    sentenceText: getSentence(sentenceIndex).text,
    label: word,
    action: "add"
  });
  showToast(`已把 ${word} 收进本套生词本`);
  renderAll({ preserveScroll: true });
}

function removeWord(id) {
  const index = state.wordbook.findIndex((word) => word.id === id);
  if (index < 0) return;
  const removed = state.wordbook[index];
  state.wordbook.splice(index, 1);
  showToast(`已从生词本移除 ${removed.word}`);
  openWordbookModal();
  renderAll({ preserveScroll: true });
}

function replayWordSentence(sentenceIndex) {
  closeModal();
  if (state.step === 6) {
    state.step = 3;
    state.loop = true;
    state.speed = 1;
  }
  state.currentSentence = sentenceIndex;
  audio.pause();
  audio.currentTime = getSentence(sentenceIndex).start;
  audio.playbackRate = state.speed;
  renderAll({ resetScroll: true });
  audio.play().catch(() => showToast("音频无法播放"));
}

function openModal(content) {
  modalRootEl.innerHTML = `<div class="modal-backdrop">${content}</div>`;
}

function closeModal() {
  stopAssessmentAudio();
  modalRootEl.innerHTML = "";
}

async function refreshProfileBadge() {
  const badge = document.getElementById("dueReviewBadge");
  if (!badge) return;
  try {
    const response = await fetch("/api/profile", { cache: "no-store" });
    if (!response.ok) throw new Error("profile unavailable");
    const profile = await response.json();
    state.profileData = profile;
    const due = Number(profile.review?.due || 0);
    badge.textContent = String(due);
    badge.style.display = due > 0 ? "inline-flex" : "none";
    maybeShowBaselinePrompt(profile);
  } catch {
    badge.style.display = "none";
  }
}

function maybeShowBaselinePrompt(profile) {
  if (baselinePromptChecked || state.assessment?.active || modalRootEl.innerHTML) return;
  baselinePromptChecked = true;
  const progress = profile.progress || {};
  if (progress.pre || localStorage.getItem("baseline_prompt_dismissed") === "1") return;
  renderBaselinePrompt();
}

function renderBaselinePrompt() {
  openModal(`
    <section class="modal-card assessment-prompt" role="dialog" aria-modal="true" aria-labelledby="baselinePromptTitle">
      <div class="modal-header">
        <div>
          <p class="eyebrow">PRE-TEST · 5 QUESTIONS</p>
          <h2 id="baselinePromptTitle">先做一套 5 题基线测</h2>
          <p>用现有材料快速记录当前水平。14 天后再次完成同一组题，就能看到自己的真实提升，而不只是刷题数量。</p>
        </div>
        <button class="modal-close" type="button" data-action="dismiss-baseline" aria-label="关闭">${icon("x")}</button>
      </div>
      <div class="modal-body">
        <div class="assessment-prompt-points">
          <div><strong>5 题</strong><span>固定基线题组</span></div>
          <div><strong>约 8 分钟</strong><span>可回放音频</span></div>
          <div><strong>14 天</strong><span>后测周期</span></div>
        </div>
        <div class="tip-box blue" style="margin-top:0">
          <strong>为什么要先测一次？</strong>
          没有前后对比，就很难证明精听是否有效。基线测和后测使用同一组 5 道题，分数会写入学习画像的前后测进度。
        </div>
      </div>
      <div class="modal-footer">
        <button class="btn ghost" type="button" data-action="dismiss-baseline">暂时跳过</button>
        <button class="btn primary" type="button" data-action="start-assessment" data-phase="pre">${icon("play", "sm")} 开始基线测</button>
      </div>
    </section>
  `);
}

function dismissBaselinePrompt() {
  try {
    localStorage.setItem("baseline_prompt_dismissed", "1");
  } catch {}
  closeModal();
}

function stopAssessmentAudio() {
  if (assessmentAudio) assessmentAudio.pause();
  assessmentPlayingGroup = null;
}

async function startAssessment(phase) {
  const assessmentPhase = phase === "post" ? "post" : "pre";
  stopAssessmentAudio();
  closeModal();
  openModal(`
    <section class="modal-card assessment-modal" role="dialog" aria-modal="true">
      <div class="modal-header"><div><h2>${assessmentPhase === "pre" ? "准备基线测" : "准备后测"}</h2><p>正在载入 5 道固定评估题…</p></div></div>
      <div class="modal-body"><div class="empty-note">正在载入音频与题目…</div></div>
    </section>
  `);
  try {
    const sources = [
      { id: "campus-service", limit: 3 },
      { id: "career-workshop", limit: 2 }
    ];
    const materials = await Promise.all(
      sources.map(async (source) => {
        const response = await fetch(`/api/materials/${source.id}`, { cache: "no-store" });
        const payload = await response.json();
        if (!response.ok) throw new Error(payload.error || "基线材料加载失败");
        return { material: payload, limit: source.limit };
      })
    );
    const groups = [];
    const items = [];
    materials.forEach(({ material, limit }) => {
      const groupIndex = groups.length;
      const selectedQuestions = (material.questions || []).slice(0, limit);
      groups.push({
        materialId: material.id,
        title: material.title,
        audioUrl: material.audio_url,
        questions: selectedQuestions
      });
      selectedQuestions.forEach((question, questionIndex) => {
        items.push({
          key: `${material.id}:${question.id || questionIndex}`,
          groupIndex,
          question
        });
      });
    });
    if (items.length !== 5) throw new Error("基线题组不是 5 题，请检查材料数据");
    state.assessment = {
      active: true,
      phase: assessmentPhase,
      groups,
      items,
      answers: {},
      submitted: false,
      score: null,
      total: items.length,
      percentage: null,
      improvement: null
    };
    renderAssessmentModal();
  } catch (error) {
    closeModal();
    showToast(error.message || "评估题加载失败");
  }
}

function playAssessmentAudio(groupIndex) {
  if (!state.assessment) return;
  const group = state.assessment.groups[groupIndex];
  if (!group) return;
  if (!assessmentAudio) assessmentAudio = new Audio();
  if (assessmentPlayingGroup === groupIndex) {
    assessmentAudio.pause();
    assessmentPlayingGroup = null;
    renderAssessmentModal();
    return;
  }
  assessmentAudio.pause();
  assessmentAudio.src = group.audioUrl;
  assessmentAudio.currentTime = 0;
  assessmentAudio.onended = () => {
    assessmentPlayingGroup = null;
    if (state.assessment?.active) renderAssessmentModal();
  };
  assessmentPlayingGroup = groupIndex;
  assessmentAudio.play().catch(() => showToast("评估音频无法播放"));
  renderAssessmentModal();
}

function renderAssessmentModal() {
  const assessment = state.assessment;
  if (!assessment) return;
  const answered = Object.keys(assessment.answers).length;
  const groupMarkup = assessment.groups.map((group, groupIndex) => {
    const groupItems = assessment.items.filter((item) => item.groupIndex === groupIndex);
    return `
      <section class="assessment-group">
        <div class="assessment-group-head">
          <div><span>材料 ${groupIndex + 1}</span><strong>${escapeHtml(group.title)}</strong></div>
          <button class="btn small" type="button" data-action="assessment-play-audio" data-group-index="${groupIndex}">
            ${icon(assessmentPlayingGroup === groupIndex ? "pause" : "play", "sm")}
            ${assessmentPlayingGroup === groupIndex ? "暂停音频" : "播放音频"}
          </button>
        </div>
        <div class="assessment-question-list">
          ${groupItems.map((item) => {
            const question = item.question;
            const selected = assessment.answers[item.key];
            const submitted = assessment.submitted;
            const optionMarkup = question.options.map((option, optionIndex) => {
              let cls = selected === optionIndex ? "selected" : "";
              if (submitted && optionIndex === question.answer) cls += " correct-answer";
              if (submitted && selected === optionIndex && selected !== question.answer) cls += " wrong-answer";
              return `
                <button type="button" class="option-btn ${cls}" data-action="assessment-answer"
                  data-key="${escapeHtml(item.key)}" data-option="${optionIndex}" ${submitted ? "disabled" : ""}>
                  <span class="letter">${String.fromCharCode(65 + optionIndex)}</span><span>${escapeHtml(option)}</span>
                </button>
              `;
            }).join("");
            return `
              <article class="assessment-question ${selected != null ? "answered" : ""}">
                <div class="assessment-question-head"><span>Q${assessment.items.indexOf(item) + 1}</span><em>${escapeHtml(question.type || "听力选择")}</em></div>
                <h4>${escapeHtml(question.stem)}</h4>
                <div class="options">${optionMarkup}</div>
              </article>
            `;
          }).join("")}
        </div>
      </section>
    `;
  }).join("");

  const resultMarkup = assessment.submitted ? `
    <div class="assessment-result-card">
      <span>${assessment.phase === "pre" ? "基线测已完成" : "14 天后测已完成"}</span>
      <strong>${assessment.score} / ${assessment.total}</strong>
      <p>正确率 ${assessment.percentage}%${assessment.phase === "pre" ? "，14 天后回到能力画像完成后测即可查看提升。" : assessment.improvement ? `，相比基线提升 ${escapeHtml(assessment.improvement.label)}。` : "。"}</p>
    </div>
  ` : "";

  openModal(`
    <section class="modal-card assessment-modal" role="dialog" aria-modal="true" aria-labelledby="assessmentTitle">
      <div class="modal-header">
        <div>
          <p class="eyebrow">${assessment.phase === "pre" ? "PRE-TEST" : "POST-TEST · 14 DAYS"}</p>
          <h2 id="assessmentTitle">${assessment.phase === "pre" ? "5 题基线测" : "14 天后测"}</h2>
          <p>先播放每段材料音频，再完成 5 道题。提交后答案会记录为 assessment 事件，用于前后测对比。</p>
        </div>
        <button class="modal-close" type="button" data-action="close-modal" aria-label="关闭">${icon("x")}</button>
      </div>
      <div class="modal-body">
        ${resultMarkup}
        ${groupMarkup}
      </div>
      <div class="modal-footer">
        ${assessment.submitted
          ? `<button class="btn primary" type="button" data-action="close-modal">完成并返回</button>`
          : `<span class="assessment-progress">已答 ${answered} / ${assessment.total}</span><button class="btn primary" type="button" data-action="assessment-submit" ${answered === assessment.total ? "" : "disabled"}>提交前后测</button>`}
      </div>
    </section>
  `);
}

function selectAssessmentAnswer(key, optionIndex) {
  if (!state.assessment || state.assessment.submitted) return;
  state.assessment.answers[key] = optionIndex;
  renderAssessmentModal();
}

async function submitAssessment() {
  const assessment = state.assessment;
  if (!assessment || assessment.submitted || Object.keys(assessment.answers).length !== assessment.total) return;
  const score = assessment.items.filter((item) => assessment.answers[item.key] === item.question.answer).length;
  const percentage = Math.round((score / assessment.total) * 1000) / 10;
  assessment.submitted = true;
  assessment.score = score;
  assessment.percentage = percentage;
  stopAssessmentAudio();
  try {
    const response = await fetch("/api/events", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        type: "assessment",
        phase: assessment.phase,
        materialId: "assessment-baseline",
        score,
        total: assessment.total,
        correctCount: score,
        percentage
      })
    });
    if (!response.ok) throw new Error("assessment event failed");
    const profileResponse = await fetch("/api/profile", { cache: "no-store" });
    const profile = await profileResponse.json();
    state.profileData = profile;
    assessment.improvement = profile.progress?.improvement || null;
    refreshProfileBadge();
  } catch {
    showToast("前后测结果已生成本地结果，但暂未写入后端");
  }
  renderAssessmentModal();
}

async function openProfileModal() {
  openModal(`
    <section class="modal-card profile-modal" role="dialog" aria-modal="true" aria-labelledby="profileTitle">
      <div class="modal-header">
        <div><h2 id="profileTitle">学习能力画像</h2><p>正在按本地规则聚合答题、卡点、跟读、复听和错题复习事件…</p></div>
        <button class="modal-close" type="button" data-action="close-modal" aria-label="关闭">${icon("x")}</button>
      </div>
      <div class="modal-body"><div class="empty-note">正在生成能力画像…</div></div>
    </section>
  `);
  try {
    const response = await fetch("/api/profile", { cache: "no-store" });
    const profile = await response.json();
    if (!response.ok) throw new Error(profile.error || "画像加载失败");
    state.profileData = profile;
    renderProfileModal();
    refreshProfileBadge();
  } catch (error) {
    openModal(`
      <section class="modal-card profile-modal" role="dialog" aria-modal="true">
        <div class="modal-header"><div><h2>学习能力画像</h2><p>画像加载失败</p></div><button class="modal-close" type="button" data-action="close-modal">${icon("x")}</button></div>
        <div class="modal-body"><div class="empty-note">${escapeHtml(error.message || "请稍后重试")}</div></div>
        <div class="modal-footer"><button class="btn" type="button" data-action="close-modal">关闭</button></div>
      </section>
    `);
  }
}

function renderProfileModal() {
  const profile = state.profileData;
  if (!profile) {
    openProfileModal();
    return;
  }
  const dimensions = profile.dimensions || [];
  const weakest = profile.weakest;
  const strongest = profile.strongest;
  const evaluation = profile.evaluation || {};
  const evaluationDimensions = evaluation.dimensions || [];
  const todayPlan = profile.today_plan || [];
  const dailyGoal = profile.daily_goal || { minutes: 15, questions: 3, shadow_sentences: 1, description: "3 道题 + 1 句跟读，约 15 分钟" };
  const completedToday = todayPlan.filter((item) => item.completed).length;
  const emptyPlanNote = dailyGoal.stage === "pre_exam"
    ? "当前没有待复习的错题卡，考前保持轻量回忆即可。"
    : "完成一次练习后会自动生成今日任务。";
  const nextDay = profile.planning?.nextDay || null;
  const nextDayTask = nextDay?.task || null;
  const planProvider = dailyGoal.provider || "rules";
  const planProviderLabel = planProvider === "llm"
    ? "AI 计划（llm）"
    : planProvider === "rules"
      ? (profile.planning?.fallbackReason ? "规则回退（rules）" : "规则计划（rules）")
      : planProvider;
  const nextDiagnosis = nextDay?.diagnosis || {};
  const diagnosisProvider = nextDiagnosis.providerUsed || nextDiagnosis.provider || "rules";
  const diagnosisFallback = Boolean(nextDiagnosis.fallback);
  const diagnosisSourceLabel = diagnosisFallback
    ? "规则回退诊断"
    : diagnosisProvider === "llm" ? "AI 诊断" : "规则诊断";
  const nextDayMarkup = nextDay?.diagnosisCode ? `
    <div class="next-day-focus">
      <div class="next-day-head">
        <div>
          <span class="today-plan-kicker">NEXT DAY · 错因自适应</span>
          <strong>明日重点 · ${escapeHtml(nextDay.diagnosisLabel || nextDay.diagnosisCode)}</strong>
        </div>
        <div class="next-day-badges">
          <span class="soft-pill orange">${escapeHtml(nextDay.diagnosisCode)}</span>
          <span class="soft-pill ${diagnosisFallback || diagnosisProvider !== "llm" ? "blue" : "lime"}">${escapeHtml(diagnosisSourceLabel)}</span>
        </div>
      </div>
      ${nextDayTask ? `
        <button type="button" class="next-day-task" data-action="profile-today-task"
          data-kind="${escapeHtml(nextDayTask.kind || "")}" data-step="${nextDayTask.targetStep || 2}"
          data-material-id="${escapeHtml(nextDayTask.materialId || "")}"
          data-sentence="${nextDayTask.sentenceIndex == null ? "" : nextDayTask.sentenceIndex}">
          <span class="next-day-task-copy">
            <strong>${escapeHtml(nextDayTask.title || "同类题迁移")}</strong>
            <small>${escapeHtml(nextDayTask.subtitle || "")}</small>
          </span>
          ${icon("chevronRight", "sm")}
        </button>
        <p>${escapeHtml(nextDayTask.reason || nextDay.reason || "")}</p>
        <em class="next-day-mapping">${escapeHtml(nextDay.diagnosisCode)} → ${escapeHtml(nextDayTask.materialId || "")}${nextDayTask.questionNumber != null ? ` · 第 ${escapeHtml(nextDayTask.questionNumber)} 题` : ""}</em>
      ` : `<p>${escapeHtml(nextDay.reason || "明日按当前阶段规则安排。")}</p>`}
    </div>
  ` : "";
  const assessmentProgress = profile.progress || {};
  const preAssessment = assessmentProgress.pre || null;
  const postAssessment = assessmentProgress.post || null;
  let assessmentBody = "";
  if (!preAssessment) {
    assessmentBody = `
      <div class="assessment-progress-copy">
        <span class="today-plan-kicker">PRE-TEST · 5 QUESTIONS</span>
        <h3>先建立你的听力基线</h3>
        <p>完成一套固定 5 题基线测，14 天后再次完成同一组题，就能看到前后测提升。</p>
      </div>
      <button class="btn primary" type="button" data-action="start-assessment" data-phase="pre">${icon("play", "sm")} 开始 5 题基线测</button>
    `;
  } else if (!postAssessment) {
    const daysSince = Number(assessmentProgress.daysSincePre || 0);
    const daysUntil = Number(assessmentProgress.daysUntilPost || 0);
    if (assessmentProgress.postDue) {
      assessmentBody = `
        <div class="assessment-progress-copy">
          <span class="today-plan-kicker">POST-TEST READY</span>
          <h3>距基线测已 ${daysSince} 天，该做后测了</h3>
          <p>基线成绩：${preAssessment.score}/${preAssessment.total}（${preAssessment.percentage}%）。完成后可立即查看真实提升。</p>
        </div>
        <button class="btn lime" type="button" data-action="start-assessment" data-phase="post">${icon("play", "sm")} 开始 14 天后测</button>
      `;
    } else {
      const ratio = Math.min(100, Math.max(0, (daysSince / assessmentProgress.requiredDays) * 100));
      assessmentBody = `
        <div class="assessment-progress-copy">
          <span class="today-plan-kicker">PRE-TEST RECORDED</span>
          <h3>基线测已完成：${preAssessment.score}/${preAssessment.total}</h3>
          <p>正确率 ${preAssessment.percentage}%。还需 ${daysUntil} 天解锁 14 天后测。</p>
          <div class="assessment-countdown"><span style="width:${ratio}%"></span></div>
        </div>
        <span class="soft-pill blue">${daysSince}/${assessmentProgress.requiredDays} 天</span>
      `;
    }
  } else {
    const gain = assessmentProgress.improvement || {};
    const delta = Number(gain.scoreDelta || 0);
    assessmentBody = `
      <div class="assessment-progress-copy">
        <span class="today-plan-kicker">PRE → POST · 14 DAYS</span>
        <h3>${preAssessment.score}/${preAssessment.total} → ${postAssessment.score}/${postAssessment.total}</h3>
        <p>正确率 ${preAssessment.percentage}% → ${postAssessment.percentage}%，提升 ${escapeHtml(gain.label || `${delta} 题`)}。</p>
      </div>
      <span class="assessment-delta ${delta > 0 ? "positive" : delta < 0 ? "negative" : "neutral"}">${delta > 0 ? "+" : ""}${delta} 题</span>
    `;
  }
  const todayPlanMarkup = todayPlan.map((item) => `
    <button type="button" class="today-task ${item.completed ? "completed" : ""}" data-action="profile-today-task"
      data-kind="${escapeHtml(item.kind || "")}" data-step="${item.targetStep || 1}"
      data-material-id="${escapeHtml(item.materialId || "")}" data-sentence="${item.sentenceIndex == null ? "" : item.sentenceIndex}">
      <span class="today-task-check">${item.completed ? icon("check", "sm") : ""}</span>
      <span class="today-task-copy">
        <strong>${escapeHtml(item.title || "今日任务")}</strong>
        <small>${escapeHtml(item.subtitle || "")}</small>
        ${item.reason ? `<em class="today-task-reason">${escapeHtml(item.reason)}</em>` : ""}
      </span>
      <span class="today-task-progress">${Math.min(item.progress || 0, item.target || 1)}/${item.target || 1}</span>
      ${icon("chevronRight", "sm")}
    </button>
  `).join("");
  const dimensionMarkup = dimensions.map((item) => {
    const score = item.score == null ? null : Math.max(0, Math.min(100, item.score));
    const tone = score == null ? "unknown" : score < 60 ? "weak" : score < 80 ? "mid" : "strong";
    return `
      <div class="profile-dimension ${tone} ${weakest?.key === item.key ? "weakest" : ""}">
        <div class="profile-dimension-head">
          <span>${escapeHtml(item.label)}</span>
          <strong>${score == null ? "--" : Math.round(score)}</strong>
        </div>
        <div class="profile-bar"><span style="width:${score == null ? 0 : score}%"></span></div>
        <div class="profile-dimension-meta">
          <span>${escapeHtml(item.status)}</span>
          <em>${item.attempts ? `${item.correct}/${item.attempts} 题` : item.signals ? `${item.signals} 个语音信号` : "暂无作答"}</em>
        </div>
      </div>
    `;
  }).join("");

  const trendMarkup = (profile.trend || []).length
    ? profile.trend.map((item) => `
        <div class="profile-trend-bar" title="${item.date} · ${item.answers} 题 · ${item.accuracy}%">
          <span style="height:${Math.max(6, item.accuracy)}%"></span>
          <small>${item.date.slice(5)}</small>
        </div>
      `).join("")
    : '<div class="empty-note" style="grid-column:1/-1">完成答题后，这里会出现近 7 天正确率趋势。</div>';

  const recommendations = profile.recommendations || [];
  const recommendationMarkup = recommendations.length
    ? recommendations.map((item) => `
        <button type="button" class="profile-recommendation" data-action="profile-open-recommendation"
          data-kind="${escapeHtml(item.kind)}" data-material-id="${escapeHtml(item.id)}" data-target-step="${item.targetStep || 1}">
          <span class="profile-rec-kind">${item.kind === "paper" ? "整套模考" : "专项材料"}</span>
          <div><strong>${escapeHtml(item.title)}</strong><p>${escapeHtml(item.reason || item.subtitle || "")}</p></div>
          ${icon("chevronRight", "sm")}
        </button>
      `).join("")
    : '<div class="empty-note">暂时没有推荐材料。</div>';

  const dueCards = profile.review?.dueCards || [];
  const reviewMarkup = dueCards.length
    ? dueCards.map((card) => `
        <article class="review-queue-card">
          <div class="review-queue-top">
            <span class="soft-pill orange">${escapeHtml(card.dimension ? (DIMENSION_LABELS[card.dimension] || card.dimension) : "错题复习")}</span>
            <small>第 ${Number(card.reviewCount || 0) + 1} 次复习 · 错 ${card.wrongCount || 1} 次</small>
          </div>
          <h4>${escapeHtml(card.stem || "错题复习卡")}</h4>
          ${card.evidenceText ? `<p class="review-queue-evidence">${escapeHtml(card.evidenceText)}</p>` : ""}
          <div class="review-queue-actions">
            <button class="btn small" type="button" data-action="review-open" data-material-id="${escapeHtml(card.materialId)}" data-sentence="${Number(card.evidence ?? 0)}">${icon("headphones", "sm")} 重听原句</button>
            <button class="btn small" type="button" data-action="review-mark" data-result="again" data-card-id="${escapeHtml(card.id)}">还不熟</button>
            <button class="btn small lime" type="button" data-action="review-mark" data-result="know" data-card-id="${escapeHtml(card.id)}">掌握了</button>
          </div>
        </article>
      `).join("")
    : '<div class="empty-note">当前没有到期错题卡。答错题目后，系统会按 1 → 3 → 7 → 15 → 30 天的节奏生成复习任务。</div>';

  openModal(`
    <section class="modal-card profile-modal" role="dialog" aria-modal="true" aria-labelledby="profileTitle">
      <div class="modal-header">
        <div>
          <div class="profile-title-row">
            <h2 id="profileTitle">学习能力画像</h2>
            <span class="provider-pill">${escapeHtml(profile.providerLabel || "本地规则引擎")}</span>
          </div>
          <p>${escapeHtml(profile.methodology || "六维分数由学习事件与规则评分得到，不代表模型概率。")}</p>
        </div>
        <button class="modal-close" type="button" data-action="close-modal" aria-label="关闭">${icon("x")}</button>
      </div>
      <div class="modal-body">
        <div class="profile-summary-strip">
          <div><strong>${profile.accuracy == null ? "--" : `${profile.accuracy}%`}</strong><span>总体正确率</span></div>
          <div><strong>${profile.totalAnswers || 0}</strong><span>累计作答</span></div>
          <div><strong>${profile.streak_days || 0}</strong><span>连续学习天数</span></div>
          <div><strong>${profile.totalEvents || 0}</strong><span>学习事件</span></div>
          <div><strong>${profile.review?.due || 0}</strong><span>到期复习</span></div>
        </div>

        ${weakest ? `
          <div class="profile-callout weak">
            <span>当前最弱项</span>
            <strong>${escapeHtml(weakest.label)} · ${Math.round(weakest.score)} 分</strong>
            <p>${strongest ? `相对优势：${escapeHtml(strongest.label)}（${Math.round(strongest.score)} 分）。` : "先围绕最弱项完成一次针对性练习。"}</p>
          </div>
        ` : `
          <div class="profile-callout empty">
            <span>建立能力基线</span>
            <strong>还没有足够的学习事件</strong>
            <p>完成一套模考或单篇练习并标记卡点后，六维能力画像会自动生成。</p>
          </div>
        `}

        <section class="assessment-progress-card ${preAssessment && postAssessment ? "completed" : assessmentProgress.postDue ? "due" : ""}">
          ${assessmentBody}
        </section>

        <section class="today-plan-card">
          <div class="today-plan-head">
            <div>
              <span class="today-plan-kicker">TODAY · ${dailyGoal.minutes || 15} MIN</span>
              <h3>今日任务</h3>
              <p>${escapeHtml(dailyGoal.description || "3 道题 + 1 句跟读，约 15 分钟")}</p>
              ${dailyGoal.stageLabel ? `<p class="today-plan-stage">${escapeHtml(dailyGoal.stageLabel)} · 距考试 ${dailyGoal.daysToExam ?? "—"} 天 · 计划来源 ${escapeHtml(planProviderLabel)}</p>` : ""}
            </div>
            <div class="today-plan-actions">
              <button class="micro-btn" type="button" data-action="edit-plan-settings">${icon("edit", "sm")} 计划设置</button>
              <div class="streak-badge">
                <strong>${profile.streak_days || 0}</strong>
                <span>天连续学习</span>
              </div>
            </div>
          </div>
          <div class="today-task-list">${todayPlanMarkup || `<div class="empty-note">${escapeHtml(emptyPlanNote)}</div>`}</div>
          ${nextDayMarkup}
          <div class="today-plan-footer">
            <span>今日进度</span>
            <strong>${completedToday}/${todayPlan.length} 已完成</strong>
          </div>
        </section>

        <h3 class="profile-section-title">六维能力</h3>
        <div class="profile-dimension-grid">${dimensionMarkup}</div>

        <div class="profile-evaluation ${evaluation.accuracy == null ? "pending" : "ready"}">
          <div class="profile-evaluation-head">
            <div>
              <span>诊断准确率实测</span>
              <strong>${evaluation.accuracy == null ? "待实测" : `${evaluation.accuracy}%`}</strong>
            </div>
            <small>${evaluation.judged ? `基于 ${evaluation.judged} 条有效反馈` : "等待用户反馈"}</small>
          </div>
          <p>${escapeHtml(evaluation.note || "准确率只统计用户主动确认的诊断反馈；没有反馈时不会估算。")}</p>
          ${evaluation.feedbackCount ? `
            <div class="profile-evaluation-stats">
              <span>准确 <b>${evaluation.confirmed || 0}</b></span>
              <span>不准确 <b>${evaluation.rejected || 0}</b></span>
              <span>不确定 <b>${evaluation.unsure || 0}</b></span>
            </div>
            ${evaluationDimensions.length ? `<div class="profile-evaluation-dimensions">${evaluationDimensions.map((item) => `<span>${escapeHtml(item.label)}：${item.accuracy == null ? "待判" : `${item.accuracy}%`}（${item.confirmed}/${item.judged}）</span>`).join("")}</div>` : ""}
          ` : ""}
        </div>

        <h3 class="profile-section-title">近 7 天趋势</h3>
        <div class="profile-trend">${trendMarkup}</div>

        <div class="profile-columns">
          <div>
            <h3 class="profile-section-title">下一步推荐 <span>根据最弱项排序</span></h3>
            <div class="profile-recommendations">${recommendationMarkup}</div>
          </div>
          <div>
            <h3 class="profile-section-title">间隔复习队列 <span>${profile.review?.due || 0} 张到期</span></h3>
            <div class="review-queue">${reviewMarkup}</div>
          </div>
        </div>
      </div>
      <div class="modal-footer">
        <button class="btn" type="button" data-action="close-modal">关闭</button>
        <button class="btn primary" type="button" data-action="open-profile">${icon("refresh")} 刷新画像</button>
      </div>
    </section>
  `);
}

const DIMENSION_LABELS = {
  main_idea: "主旨理解",
  detail: "细节捕捉",
  inference: "推断判断",
  number: "数字信息",
  scene_vocab: "场景词汇",
  phonetic: "语音辨识"
};

async function openProfileRecommendation(kind, materialId, targetStep) {
  if (!materialId) return;
  closeModal();
  if (kind === "paper") {
    await choosePaper(materialId);
    return;
  }
  await chooseMaterial(materialId);
  const step = Math.max(1, Math.min(6, Number(targetStep) || 1));
  if (step !== 1) goToStep(step);
}

async function openProfileTodayTask(kind, materialId, targetStep, sentenceIndex) {
  closeModal();
  if (kind === "review_card" && materialId) {
    await openReviewCard(materialId, Number(sentenceIndex) || 0);
    return;
  }
  if (state.mode === "exam") setTrainingMode("practice");
  if (materialId && materialId !== state.materialId) {
    await chooseMaterial(materialId);
  }
  const step = Math.max(1, Math.min(6, Number(targetStep) || 1));
  if (state.step !== step) goToStep(step);
  else renderAll({ resetScroll: true });
  const taskLabel = kind === "targeted_practice" ? "自适应迁移任务" : "今日任务";
  showToast(`已跳转到${taskLabel} · 第 ${step} 步`);
}

function openPlanSettingsModal() {
  const goal = state.profileData?.daily_goal || {};
  const defaultExamDate = goal.examDate || new Date(Date.now() + 30 * 86400000).toISOString().slice(0, 10);
  openModal(`
    <section class="modal-card boundary-modal" role="dialog" aria-modal="true" aria-labelledby="planSettingsTitle">
      <div class="modal-header">
        <div>
          <h2 id="planSettingsTitle">备考计划设置</h2>
          <p>考试日期决定基础期、强化期、冲刺期与考前阶段的每日任务白名单。</p>
        </div>
        <button class="modal-close" type="button" data-action="close-modal" aria-label="关闭">${icon("x")}</button>
      </div>
      <div class="modal-body">
        <div class="boundary-grid">
          <div class="field"><label for="examDateInput">考试日期</label><input id="examDateInput" type="date" value="${escapeHtml(defaultExamDate)}" /></div>
          <div class="field"><label for="dailyMinutesInput">每日计划分钟数</label><input id="dailyMinutesInput" type="number" min="5" max="120" step="1" value="${Number(goal.configuredMinutes || goal.minutes || 15)}" /></div>
        </div>
        <div class="tip-box blue" style="margin-top:0">
          <strong>阶段任务约束</strong>
          超过 21 天为基础期；8–21 天为强化期；3–7 天为冲刺期；考前 2 天只保留错题复习卡，且计划不超过 10 分钟。
        </div>
      </div>
      <div class="modal-footer">
        <button class="btn" type="button" data-action="close-modal">取消</button>
        <button class="btn primary" type="button" data-action="save-plan-settings">${icon("save")} 保存并重新规划</button>
      </div>
    </section>
  `);
}

async function savePlanSettings() {
  const examDate = document.getElementById("examDateInput")?.value?.trim();
  const dailyMinutes = Number(document.getElementById("dailyMinutesInput")?.value);
  if (!examDate || !Number.isFinite(dailyMinutes)) {
    showToast("请填写考试日期和每日分钟数");
    return;
  }
  try {
    const response = await fetch("/api/plan/settings", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ examDate, dailyMinutes: Math.round(dailyMinutes) })
    });
    const payload = await response.json();
    if (!response.ok) throw new Error(payload.error || "保存计划设置失败");
    closeModal();
    await openProfileModal();
    showToast("备考设置已保存，今日任务已重新规划");
  } catch (error) {
    showToast(error.message || "保存计划设置失败");
  }
}

async function openReviewCard(materialId, sentenceIndex) {
  closeModal();
  await chooseMaterial(materialId);
  const evidence = Math.max(0, Number(sentenceIndex) || 0);
  if (!state.sentences[evidence]) {
    showToast("找不到这张错题卡对应的原文句子");
    return;
  }
  state.currentSentence = evidence;
  state.stuck.add(evidence);
  if (state.step === 3) renderAll({ resetScroll: true });
  else goToStep(3);
  selectSentence(evidence);
  showToast("已定位到错题依据句，先不看选项再听一遍");
}

async function markReviewCard(cardId, result) {
  try {
    const response = await fetch(`/api/review/cards/${encodeURIComponent(cardId)}/review`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ result })
    });
    const payload = await response.json();
    if (!response.ok) throw new Error(payload.error || "复习记录保存失败");
    showToast(result === "know" ? `已掌握，下次复习：${payload.nextInterval}` : "已加入 10 分钟后的再次复习");
    await openProfileModal();
  } catch (error) {
    showToast(error.message || "复习记录保存失败");
  }
}

function openWordbookModal() {
  const items = state.wordbook.length
    ? state.wordbook.map((entry) => {
        const sentence = getSentence(entry.sentenceIndex);
        return `
          <article class="word-entry">
            <div class="word-entry-top">
              <div><h3>${escapeHtml(entry.word)}</h3><span class="ipa">${escapeHtml(entry.ipa)}</span></div>
              <button class="btn ghost small" type="button" data-action="remove-word" data-word-id="${escapeHtml(entry.id)}" title="移除">${icon("trash", "sm")}</button>
            </div>
            <p class="word-meaning">${escapeHtml(entry.meaning)}</p>
            <div class="word-context">${escapeHtml(sentence.text)}</div>
            <div class="word-entry-footer">
              <span class="word-source">${escapeHtml(entry.reason)} · S${String(entry.sentenceIndex + 1).padStart(2, "0")} · ${formatTime(sentence.start)}</span>
              <button class="btn small" type="button" data-action="wordbook-replay" data-sentence="${entry.sentenceIndex}">${icon("headphones", "sm")} 重听原句</button>
            </div>
          </article>
        `;
      }).join("")
    : '<div class="empty-note">这套材料还没有生词。回到原文精听，标记你不熟的词。</div>';

  openModal(`
    <section class="modal-card" role="dialog" aria-modal="true" aria-labelledby="wordbookTitle">
      <div class="modal-header">
        <div>
          <h2 id="wordbookTitle">本套生词本</h2>
          <p>只收本次听力里出现的词。每一条都带原句和声音，不脱离语境背单词。</p>
        </div>
        <button class="modal-close" type="button" data-action="close-modal" aria-label="关闭">${icon("x")}</button>
      </div>
      <div class="modal-body">
        <div class="word-list">${items}</div>
      </div>
      <div class="modal-footer">
        <button class="btn" type="button" data-action="close-modal">关闭</button>
        ${state.wordbook.length && state.stuck.size ? `<button class="btn primary" type="button" data-action="wordbook-replay" data-sentence="${getStuckIndices()[0]}">${icon("headphones")} 重听本套卡点</button>` : ""}
      </div>
    </section>
  `);
}

async function refreshMaterialCatalog() {
  try {
    const [materialsResponse, papersResponse] = await Promise.all([
      fetch("/api/materials", { cache: "no-store" }),
      fetch("/api/papers", { cache: "no-store" })
    ]);
    if (!materialsResponse.ok || !papersResponse.ok) throw new Error("catalog unavailable");
    const [materialsPayload, papersPayload] = await Promise.all([
      materialsResponse.json(),
      papersResponse.json()
    ]);
    materialsCatalog = Array.isArray(materialsPayload.materials) ? materialsPayload.materials : [];
    papersCatalog = Array.isArray(papersPayload.papers) ? papersPayload.papers : [];
    backendOnline = true;
  } catch {
    backendOnline = false;
    papersCatalog = [];
    materialsCatalog = [
      {
        id: "campus-service",
        title: "校园服务通知 · 校园对话",
        subtitle: "图书馆新自习室与周末计划",
        tag: "内置演示",
        source: "library",
        level: "CET-4",
        category: "长对话",
        duration: 41.46,
        sentence_count: 6,
        question_count: 3,
        exam: "CET4",
        paper_id: null
      }
    ];
  }
}

async function openMaterialLibraryModal() {
  await refreshMaterialCatalog();
  renderMaterialLibraryModal();
}

function renderMaterialLibraryModal() {
  const matchesFilter = (item) => libraryFilter === "all" || item.exam === libraryFilter;
  const papers = papersCatalog.filter(matchesFilter);
  const library = materialsCatalog.filter((material) => !material.paper_id && material.source !== "upload" && matchesFilter(material));
  const uploads = materialsCatalog.filter((material) => material.source === "upload" && matchesFilter(material));
  const examLabels = { all: "全部", CET4: "四级", CET6: "六级", IELTS: "雅思" };
  const renderCard = (material) => {
    const current = material.id === state.materialId;
    const questions = material.question_count ? `${material.question_count} 道题` : "无题目";
    const processingLabel = ["queued", "processing"].includes(material.processing_status)
      ? "AI 精修中"
      : material.processing_status === "ready" && material.source === "upload"
        ? "AI 已增强"
        : material.source === "upload"
          ? (material.tag || "我的上传")
          : material.source_type === "real" ? "真题收录" : "仿真练习";
    return `
      <article class="material-card ${current ? "current" : ""}">
        <div class="material-cover">
          ${icon(material.source === "upload" ? "upload" : "headphones", "lg")}
          <span>${escapeHtml(material.exam_label || material.level || "专项")}</span>
        </div>
        <div class="material-card-copy">
          <div class="material-card-meta">
            <span>${escapeHtml(material.group_type || material.category || "听力材料")}</span>
            <span>${escapeHtml(processingLabel)}</span>
          </div>
          <h3>${escapeHtml(material.title)}</h3>
          <p>${escapeHtml(material.subtitle || "")}</p>
          <div class="material-stats">
            <span>${icon("clock", "sm")} ${formatTime(material.duration || 0)}</span>
            <span>${icon("list", "sm")} ${material.sentence_count || 0} 句</span>
            <span>${icon("question", "sm")} ${questions}</span>
            ${material.accent ? `<span>${escapeHtml(material.accent)}</span>` : ""}
          </div>
        </div>
        <button class="btn small ${current ? "" : "lime"}" type="button" data-action="choose-material" data-material-id="${escapeHtml(material.id)}" ${current ? "disabled" : ""}>
          ${current ? "当前使用" : "选择练习"}
        </button>
      </article>
    `;
  };

  const renderPaperCard = (paper) => `
    <article class="paper-card">
      <div class="paper-card-head">
        <div class="paper-badge"><span>${escapeHtml(paper.exam || "CET")}</span><strong>${paper.question_count || 0}</strong><small>题</small></div>
        <div class="paper-card-copy">
          <div class="material-card-meta">
            <span>${escapeHtml(paper.exam_label || paper.exam)}</span>
            ${paper.year ? `<span>${paper.year} 年 ${paper.month || ""} 月</span>` : ""}
            <span>${paper.set ? `第 ${paper.set} 套` : "完整套卷"}</span>
            <span>${paper.source_type === "real" ? "真题收录" : "仿真实训"}</span>
          </div>
          <h3>${escapeHtml(paper.title)}</h3>
          <p>${escapeHtml(paper.description || "")}</p>
          <div class="paper-sections">
            ${(paper.tags || []).map((tag) => `<span>${escapeHtml(tag)}</span>`).join("")}
          </div>
          <div class="material-stats">
            <span>${icon("clock", "sm")} 限时 ${paper.time_limit_minutes || 25} 分钟</span>
            <span>${icon("list", "sm")} ${paper.section_count || 3} 个 Section</span>
            <span>${icon("target", "sm")} 满分 ${paper.full_score || 248.5}</span>
          </div>
        </div>
        <button class="btn lime" type="button" data-action="choose-paper" data-paper-id="${escapeHtml(paper.id)}">
          进入全真模考 ${icon("arrowRight", "sm")}
        </button>
      </div>
    </article>
  `;

  const paperContent = papers.length
    ? `<div class="material-list">${papers.map(renderPaperCard).join("")}</div>`
    : `<div class="empty-note upload-empty">${libraryFilter === "CET4" ? "暂时没有四级整套试卷。" : `${examLabels[libraryFilter]}整套试卷尚未加入，后端数据模型已经支持按同一结构继续扩展。`}</div>`;

  const materialContent = library.length
    ? `<div class="material-list">${library.map(renderCard).join("")}</div>`
    : `<div class="empty-note upload-empty">当前筛选下没有单项材料。</div>`;

  openModal(`
    <section class="modal-card material-modal" role="dialog" aria-modal="true" aria-labelledby="libraryTitle">
      <div class="modal-header">
        <div>
          <h2 id="libraryTitle">听力材料库</h2>
          <p>选择整套试卷进入考场模拟，或选择单项材料自由选择六步训练。也可以上传自己的音频与原文。</p>
        </div>
        <button class="modal-close" type="button" data-action="close-modal" aria-label="关闭">${icon("x")}</button>
      </div>
      <div class="modal-body">
        <div class="library-status ${backendOnline ? "online" : "offline"}">
          <span class="live-dot ${backendOnline ? "playing" : ""}"></span>
          <span>${backendOnline ? `后端已连接 · ${papersCatalog.length} 套试卷 · ${materialsCatalog.filter((item) => !item.paper_id).length} 份专项材料` : "后端未连接 · 当前使用本地演示回退"}</span>
        </div>

        <div class="library-tabs">
          <button type="button" class="${libraryTab === "papers" ? "active" : ""}" data-action="set-library-tab" data-tab="papers">整套试卷 <span>${papersCatalog.length}</span></button>
          <button type="button" class="${libraryTab === "materials" ? "active" : ""}" data-action="set-library-tab" data-tab="materials">单项材料 <span>${materialsCatalog.filter((item) => !item.paper_id).length}</span></button>
        </div>

        <div class="library-filters" aria-label="考试类型筛选">
          ${Object.entries(examLabels).map(([value, label]) => `
            <button type="button" class="${libraryFilter === value ? "active" : ""}" data-action="set-library-filter" data-filter="${value}">${label}</button>
          `).join("")}
        </div>

        ${libraryTab === "papers" ? `
          <h3 class="library-section-title">按真实考试结构整卷模考 <span>${papers.length} 套</span></h3>
          ${paperContent}
        ` : `
          <h3 class="library-section-title">系统专项材料 <span>${library.length} 份</span></h3>
          ${materialContent}
          <div class="library-section-head">
            <h3 class="library-section-title">我的上传 <span>${uploads.length} 份</span></h3>
            <button class="btn small" type="button" data-action="open-import-modal">${icon("upload", "sm")} 上传本地材料</button>
          </div>
          ${uploads.length
            ? `<div class="material-list">${uploads.map(renderCard).join("")}</div>`
            : `<div class="empty-note upload-empty">还没有上传材料。上传音频并粘贴原文后，后端会保存到材料库，下次打开仍可选择。</div>`}
        `}
      </div>
      <div class="modal-footer">
        <button class="btn" type="button" data-action="close-modal">关闭</button>
        <button class="btn primary" type="button" data-action="open-import-modal">${icon("upload")} 上传我的听力材料</button>
      </div>
    </section>
  `);
}

async function chooseMaterial(materialId) {
  if (!materialId) return;
  if (materialId === state.materialId) {
    closeModal();
    return;
  }
  showToast("正在加载听力材料…");
  try {
    const response = await fetch(`/api/materials/${encodeURIComponent(materialId)}`, { cache: "no-store" });
    const payload = await response.json();
    if (!response.ok) throw new Error(payload.error || "材料加载失败");
    applyMaterialToSession(payload);
  } catch (error) {
    showToast(error.message || "材料加载失败，请确认后端服务正在运行");
  }
}

async function choosePaper(paperId) {
  if (!paperId) return;
  showToast("正在载入整套试卷…");
  try {
    const response = await fetch(`/api/papers/${encodeURIComponent(paperId)}`, { cache: "no-store" });
    const payload = await response.json();
    if (!response.ok) throw new Error(payload.error || "试卷加载失败");
    applyPaperToSession(payload);
  } catch (error) {
    showToast(error.message || "试卷加载失败，请确认后端服务正在运行");
  }
}

function applyPaperToSession(paper) {
  if (!paper || !Array.isArray(paper.groups) || !paper.groups.length) {
    showToast("这套试卷没有可播放的材料组");
    return;
  }
  audio.pause();
  const base = createInitialState();
  const firstGroup = paper.groups[0];
  activePaper = paper;
  state = {
    ...base,
    mode: "exam",
    material: "library",
    materialId: firstGroup.id,
    paperId: paper.id,
    paperData: paper,
    title: paper.short_title || paper.title,
    tag: `${paper.exam_label || paper.exam || "考试"} · 全真模考`,
    audioSrc: firstGroup.audio_url,
    duration: Number(firstGroup.duration) || 1,
    sentences: normalizeMaterialSentences(firstGroup.sentences),
    questions: Array.isArray(firstGroup.questions) ? firstGroup.questions : [],
    wordbook: [],
    visited: new Set([1]),
    examAnswers: {},
    examStarted: false,
    examAudioFinished: false,
    examSubmitted: false,
    examCurrentGroup: 0,
    examGroupHeard: new Set(),
    examRemaining: (Number(paper.time_limit_minutes) || 25) * 60,
    examStartTime: null
  };
  closeModal();
  loadSessionAudio();
  renderAll({ resetScroll: true });
  trackEvent("material_open", {
    materialId: paper.id,
    groupId: paper.groups[0]?.id || paper.id,
    paperId: paper.id,
    label: paper.title || ""
  });
  showToast(`已进入「${paper.short_title || paper.title}」，共 ${paper.question_count} 题`);
}

function setTrainingMode(mode) {
  if (mode !== "practice" && mode !== "exam") return;
  if (mode === state.mode) return;
  if (mode === "practice") {
    if (state.mode === "exam" && state.paperData) {
      const group = state.paperData.groups[state.examCurrentGroup] || state.paperData.groups[0];
      const material = {
        ...group,
        source: "library",
        tag: `${state.paperData.exam_label || state.paperData.exam} · 转专项训练`
      };
      audio.pause();
      applyMaterialToSession(material);
      showToast("已切换到专项自由练，仍可选择任意训练步骤");
    } else {
      showToast("当前已经是专项自由练");
    }
    return;
  }

  if (activePaper) {
    applyPaperToSession(activePaper);
    showToast("已进入考场模拟，整套音频将连续播放一遍");
  } else {
    libraryTab = "papers";
    openMaterialLibraryModal();
  }
}

function normalizeMaterialSentences(sentences) {
  return (sentences || []).map((sentence, sentenceIndex) => {
    const tokens = tokenizeText(sentence.text || "");
    const annotations = (sentence.annotations || []).map((annotation, annotationIndex) => {
      let afterIndex = Number.isInteger(annotation.afterIndex) ? annotation.afterIndex : -1;
      if (afterIndex < 0 && annotation.after) {
        afterIndex = tokens.findIndex((token) => cleanWord(token) === String(annotation.after).toLowerCase());
      }
      return {
        ...annotation,
        afterIndex: afterIndex >= 0 ? afterIndex : annotationIndex,
        uid: annotation.uid || `${sentence.id || sentenceIndex}:${annotation.id || annotationIndex}`,
        id: annotation.id || `annotation-${annotationIndex}`
      };
    });
    return {
      ...sentence,
      id: sentence.id || `S${String(sentenceIndex + 1).padStart(2, "0")}`,
      index: Number.isInteger(sentence.index) ? sentence.index : sentenceIndex,
      ipa: sentence.ipa || "音标将在离线强制对齐与发音词典处理后补全。",
      syllables: Array.isArray(sentence.syllables) ? sentence.syllables : [],
      stress: Array.isArray(sentence.stress) ? sentence.stress : [],
      soundPoints: Array.isArray(sentence.soundPoints) ? sentence.soundPoints : [],
      contrast: sentence.contrast || { heard: "逐词清楚的读法", actual: "以原音频中的真实语流为准" },
      annotations,
      vocab: Array.isArray(sentence.vocab) ? sentence.vocab : []
    };
  });
}

function applyMaterialToSession(material) {
  const pendingUpload = Boolean(material && material.source === "upload" && ["queued", "processing"].includes(material.processing?.status));
  let materialSentences = material && Array.isArray(material.sentences) ? material.sentences : [];
  if (!materialSentences.length && pendingUpload) {
    materialSentences = [{
      id: "S01",
      index: 0,
      text: "正在自动转录音频…",
      start: 0,
      end: Number(material.duration) || 60,
      annotations: [],
      words: [],
      placeholder: true
    }];
  }
  if (!material || !materialSentences.length) {
    showToast("这份材料没有可播放的句子");
    return;
  }
  audio.pause();
  clearTimeout(processingPollTimer);
  processingPollTimer = null;
  const base = createInitialState();
  const isUpload = material.source === "upload";
  state = {
    ...base,
    material: isUpload ? "upload" : "library",
    materialId: material.id,
    title: material.title || "听力材料",
    tag: material.tag || (isUpload ? "我的上传" : "系统推荐"),
    audioSrc: material.audio_url,
    duration: Number(material.duration) || 1,
    sentences: normalizeMaterialSentences(materialSentences),
    questions: Array.isArray(material.questions) ? material.questions : [],
    wordbook: Array.isArray(material.wordbook) ? material.wordbook.map((entry) => ({ ...entry })) : [],
    processing: material.processing || null,
    words: Array.isArray(material.words) ? material.words : [],
    visited: new Set([1])
  };
  closeModal();
  loadSessionAudio();
  renderAll({ resetScroll: true });
  const pending = isUpload && ["queued", "processing"].includes(state.processing?.status);
  if (pending) startProcessingPoll(material.id);
  trackEvent("material_open", {
    materialId: material.id,
    groupId: material.id,
    paperId: material.paper_id || null,
    label: material.title || ""
  });
  showToast(pending ? `已上传「${state.title}」，AI 正在后台精修材料` : `已切换到「${state.title}」，可从任意一步开始`);
}

function updateCurrentMaterialFromServer(material) {
  if (!material || material.id !== state.materialId) return false;
  state.sentences = normalizeMaterialSentences(material.sentences || []);
  state.questions = Array.isArray(material.questions) ? material.questions : state.questions;
  state.wordbook = Array.isArray(material.wordbook) ? material.wordbook : state.wordbook;
  state.words = Array.isArray(material.words) ? material.words : [];
  state.processing = material.processing || null;
  state.duration = Number(material.duration) || state.duration;
  state.currentSentence = Math.max(0, Math.min(state.currentSentence, state.sentences.length - 1));
  state.selectedAnnotation = null;
  return true;
}

function startProcessingPoll(materialId) {
  clearTimeout(processingPollTimer);
  const poll = async () => {
    if (state.material !== "upload" || state.materialId !== materialId) return;
    try {
      const response = await fetch(`/api/materials/${encodeURIComponent(materialId)}`, { cache: "no-store" });
      if (!response.ok) throw new Error("poll failed");
      const material = await response.json();
      const status = material.processing?.status || "ready";
      if (status === "queued" || status === "processing") {
        state.processing = material.processing;
        renderAll({ preserveScroll: true });
        processingPollTimer = setTimeout(poll, 1200);
        return;
      }
      updateCurrentMaterialFromServer(material);
      renderAll({ preserveScroll: true });
      if (status === "ready") showToast("AI 处理完成：转录、词级时间戳、自动出题与质检已更新");
      else showToast(material.processing?.error || "材料精修失败，可点击重新处理");
    } catch {
      processingPollTimer = setTimeout(poll, 2200);
    }
  };
  processingPollTimer = setTimeout(poll, 700);
}

function renderProcessingStatus() {
  if (state.material !== "upload" || !state.processing) return "";
  const status = state.processing.status || "ready";
  const stages = state.processing.stages || {};
  if (status === "queued" || status === "processing") {
    const transcribing = state.sentences.some((sentence) => sentence.placeholder) || state.sentences.every((sentence) => !sentence.text?.trim());
    const generatingQuestions = !state.questions.length;
    const title = transcribing
      ? "正在自动转录、出题并质检"
      : generatingQuestions ? "正在生成题目并精修这份材料" : "AI 正在后台精修这份材料";
    const detail = transcribing
      ? "音频转写 → 自动分句与真对齐 → 自动出题 → 证据质检 → 发音拆解"
      : generatingQuestions
        ? "词级强制对齐 → 自动出题 → 证据质检 → 音标与重读 → 解题信息补全"
        : "词级强制对齐 → 音标与重读 → 解题信息补全 → 质量检查";
    return `
      <div class="processing-banner processing">
        <span class="live-dot playing"></span>
        <div>
          <strong>${title}</strong>
          <p>${detail}</p>
        </div>
      </div>
    `;
  }
  if (status === "failed") {
    return `
      <div class="processing-banner failed">
        <div><strong>材料精修失败</strong><p>${escapeHtml(state.processing.error || "处理过程出现错误")}</p></div>
        <button class="micro-btn" type="button" data-action="reprocess-material">重新处理</button>
      </div>
    `;
  }
  const alignment = stages.alignment || {};
  const transcription = stages.transcription || {};
  const phonetics = stages.phonetics || {};
  const enrichment = stages.enrichment || {};
  const generation = stages.question_generation || null;
  const quality = stages.quality_check || null;
  const transcriptionLabel = transcription.status === "ready"
    ? `${transcription.provider || "auto"} · ${transcription.sentence_count || 0}句`
    : transcription.status === "skipped" ? "手动原文" : "自动";
  return `
    <div class="processing-banner ready">
      <div class="processing-summary">
        <div><span>转录</span><strong>${escapeHtml(transcriptionLabel)}</strong></div>
        <div><span>对齐</span><strong>${escapeHtml(alignment.provider || "estimated")}</strong></div>
        ${generation ? `<div><span>自动出题</span><strong>${escapeHtml(generation.provider || "rules")} · ${generation.count || 0}题</strong></div>` : ""}
        ${quality ? `<div><span>质检</span><strong>${quality.status === "passed" ? "通过" : "未通过"} · ${quality.valid_count || 0}题</strong></div>` : ""}
        <div><span>发音覆盖</span><strong>${phonetics.coverage_percent != null ? `${phonetics.coverage_percent}%` : "已生成"}</strong></div>
        <div><span>解题增强</span><strong>${escapeHtml(enrichment.provider || "rules")}</strong></div>
      </div>
      <button class="micro-btn" type="button" data-action="reprocess-material">重新处理</button>
    </div>
  `;
}

async function reprocessCurrentMaterial() {
  if (state.material !== "upload" || !state.materialId) return;
  const materialId = state.materialId;
  try {
    const response = await fetch(`/api/materials/${encodeURIComponent(materialId)}/reprocess`, { method: "POST" });
    if (!response.ok) throw new Error("重新处理失败");
    state.processing = { ...(state.processing || {}), status: "queued" };
    renderAll({ preserveScroll: true });
    startProcessingPoll(materialId);
    showToast("已重新加入 AI 处理队列");
  } catch (error) {
    showToast(error.message || "重新处理失败");
  }
}

function openSentenceBoundaryEditor(index) {
  if (state.material !== "upload") {
    showToast("只有用户上传的材料可以手动修改句界");
    return;
  }
  if (["queued", "processing"].includes(state.processing?.status)) {
    showToast("请等待 AI 处理完成后再调整句界");
    return;
  }
  const sentence = getSentence(index);
  if (!sentence) return;
  const words = sentence.words || [];
  openModal(`
    <section class="modal-card boundary-modal" role="dialog" aria-modal="true" aria-labelledby="boundaryTitle">
      <div class="modal-header">
        <div>
          <h2 id="boundaryTitle">手动修正句界</h2>
          <p>句子 S${String(index + 1).padStart(2, "0")} · 修改起止时间后将重新排列本句词级时间戳。</p>
        </div>
        <button class="modal-close" type="button" data-action="close-modal" aria-label="关闭">${icon("x")}</button>
      </div>
      <div class="modal-body">
        <div class="boundary-text">${escapeHtml(sentence.text)}</div>
        <div class="boundary-grid">
          <div class="field"><label for="boundaryStart">开始时间（秒）</label><input id="boundaryStart" type="number" min="0" step="0.01" value="${Number(sentence.start).toFixed(2)}" /></div>
          <div class="field"><label for="boundaryEnd">结束时间（秒）</label><input id="boundaryEnd" type="number" min="0" step="0.01" value="${Number(sentence.end).toFixed(2)}" /></div>
        </div>
        ${words.length ? `
          <div class="word-timing-list">
            ${words.map((word) => `<span><b>${escapeHtml(word.word)}</b> ${Number(word.start).toFixed(2)}–${Number(word.end).toFixed(2)}s</span>`).join("")}
          </div>
        ` : '<div class="empty-note">这一句暂时没有词级时间戳，修改句界后仍会保存新的句起止时间。</div>'}
        <div class="tip-box blue" style="margin-top:12px">
          <strong>句界不会越过相邻句子</strong>
          系统会把新的起止时间限制在前后句之间。如果对齐偏差较大，也可以调整后点击“重新处理”。
        </div>
      </div>
      <div class="modal-footer">
        <button class="btn" type="button" data-action="close-modal">取消</button>
        <button class="btn primary" type="button" data-action="save-boundary" data-sentence="${index}">${icon("save")} 保存句界</button>
      </div>
    </section>
  `);
}

async function saveSentenceBoundary(index) {
  if (state.material !== "upload") return;
  const start = Number(document.getElementById("boundaryStart")?.value);
  const end = Number(document.getElementById("boundaryEnd")?.value);
  if (!Number.isFinite(start) || !Number.isFinite(end) || end <= start) {
    showToast("结束时间必须晚于开始时间");
    return;
  }
  try {
    const response = await fetch(`/api/materials/${encodeURIComponent(state.materialId)}/sentences`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ sentence_index: index, start, end })
    });
    const payload = await response.json();
    if (!response.ok) throw new Error(payload.error || "保存句界失败");
    updateCurrentMaterialFromServer(payload);
    closeModal();
    renderAll({ preserveScroll: true });
    showToast("句界和词级时间戳已更新");
  } catch (error) {
    showToast(error.message || "保存句界失败");
  }
}

async function deleteUploadedMaterial(materialId) {
  if (!materialId || !materialId.startsWith("upload-")) return;
  try {
    const response = await fetch(`/api/materials/${encodeURIComponent(materialId)}`, { method: "DELETE" });
    if (!response.ok) throw new Error("删除失败");
    await refreshMaterialCatalog();
    if (state.materialId === materialId) await chooseMaterial("campus-service");
    else renderMaterialLibraryModal();
    showToast("已删除上传材料");
  } catch (error) {
    showToast(error.message || "删除失败");
  }
}

function localHistory() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    const parsed = raw ? JSON.parse(raw) : [];
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

function setLocalHistory(items) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(items.slice(0, 12)));
  } catch {
    // Local storage is a fallback when the backend is unavailable.
  }
}

async function getHistory() {
  try {
    const response = await fetch("/api/recaps", { cache: "no-store" });
    if (!response.ok) throw new Error("history unavailable");
    const payload = await response.json();
    backendOnline = true;
    return Array.isArray(payload.recaps) ? payload.recaps : [];
  } catch {
    backendOnline = false;
    return localHistory();
  }
}

async function saveRecapToHistory() {
  if (state.recapSaved) return;
  const recap = {
    title: state.title,
    elapsed: state.elapsed,
    stuck: state.stuck.size,
    words: state.wordbook.length,
    correct: questionCorrectCount(),
    total: state.questions.length,
    replacements: getAllReplacements().slice(0, 3),
    hardest: getHardestSentences().map((index) => getSentence(index).text),
    material_id: state.materialId
  };
  state.recapSaved = true;
  try {
    const response = await fetch("/api/recaps", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(recap)
    });
    if (!response.ok) throw new Error("save failed");
    backendOnline = true;
  } catch {
    const history = localHistory();
    history.unshift({ ...recap, id: Date.now(), createdAt: state.finishedAt || new Date().toISOString() });
    setLocalHistory(history);
  }
}

async function openHistoryModal() {
  const history = await getHistory();
  const items = history.length
    ? history.map((item) => `
        <article class="history-item">
          <div class="history-item-head">
            <div><h4>${escapeHtml(item.title)}</h4><time>${formatHistoryDate(item.createdAt)}</time></div>
            <span class="soft-pill lime">${formatTime(item.elapsed || 0)}</span>
          </div>
          <div class="history-stats">
            <span class="mini-chip replace">${item.stuck} 个卡点</span>
            <span class="mini-chip signal">${item.words} 个生词</span>
            <span class="mini-chip">${item.total ? `答对 ${item.correct}/${item.total}` : "无题目模式"}</span>
            ${item.replacements?.[0] ? `<span class="mini-chip replace">${escapeHtml(item.replacements[0].from)} → ${escapeHtml(item.replacements[0].to)}</span>` : ""}
          </div>
        </article>
      `).join("")
    : '<div class="empty-note">还没有保存的复盘卡。完成一次六步训练后，记录会自动出现在这里。</div>';

  openModal(`
    <section class="modal-card" role="dialog" aria-modal="true" aria-labelledby="historyTitle">
      <div class="modal-header">
        <div>
          <h2 id="historyTitle">复盘记录</h2>
          <p>${backendOnline ? "由后端保存在本机数据目录，换浏览器打开也能继续查看。" : "后端暂不可用，当前显示浏览器本地回退记录。"}</p>
        </div>
        <button class="modal-close" type="button" data-action="close-modal" aria-label="关闭">${icon("x")}</button>
      </div>
      <div class="modal-body">${items}</div>
      <div class="modal-footer"><button class="btn" type="button" data-action="close-modal">关闭</button></div>
    </section>
  `);
}

function formatHistoryDate(value) {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "刚刚";
  return date.toLocaleString("zh-CN", { month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit" });
}

function openImportModal() {
  audio.pause();
  openModal(`
    <section class="modal-card" role="dialog" aria-modal="true" aria-labelledby="importTitle">
      <div class="modal-header">
        <div>
          <h2 id="importTitle">上传我的听力材料</h2>
          <p>只上传音频也可以：后端会自动转录英文、分句、对齐、出题并质检。补充原文或题目可提高识别和命题准确度。</p>
        </div>
        <button class="modal-close" type="button" data-action="close-modal" aria-label="关闭">${icon("x")}</button>
      </div>
      <div class="modal-body">
        <div class="field">
          <label for="materialTitle">材料名称 <span>可选，默认使用音频文件名</span></label>
          <input id="materialTitle" type="text" maxlength="80" placeholder="例如：2025 年 6 月六级听力第一套" />
        </div>
        <div class="field">
          <label for="audioFile">听力音频 <span>支持 mp3 / m4a / wav</span></label>
          <input id="audioFile" type="file" accept="audio/mpeg,audio/mp4,audio/x-m4a,audio/wav,audio/*" />
        </div>
        <div class="field">
          <label for="transcriptText">原文文本 <span>可选；留空将自动转录音频</span></label>
          <textarea id="transcriptText" placeholder="可留空：上传后自动识别英文并分句。&#10;也可以粘贴原文，帮助专有名词和题目更准确。"></textarea>
        </div>
        <div class="field">
          <label for="questionsText">题干与答案 <span>可选；留空将自动生成 3–5 题</span></label>
          <textarea id="questionsText" style="min-height:92px" placeholder="What does the man plan to do?|Visit a friend|Buy a bike|Finish his paper|Join a club|C|3"></textarea>
          <div class="format-note">格式：题干|选项A|选项B|选项C|选项D|答案字母|依据句序号（从 1 开始）</div>
        </div>
        <div class="tip-box blue" style="margin-top:0">
          <strong>音频自动供给链路</strong>
          只上传音频：自动转录 → 分句与真对齐 → 自动出题 → 证据质检。提供原文或题目时会优先使用你的文本，再继续词级对齐、内容补全和质检。
        </div>
      </div>
      <div class="modal-footer">
        <button class="btn" type="button" data-action="close-modal">取消</button>
        <button class="btn primary" type="button" data-action="import-submit">${icon("upload")} 上传并进入自动处理</button>
      </div>
    </section>
  `);
}

function submitImport() {
  const fileInput = document.getElementById("audioFile");
  const transcriptInput = document.getElementById("transcriptText");
  const questionsInput = document.getElementById("questionsText");
  const titleInput = document.getElementById("materialTitle");
  const file = fileInput?.files?.[0];
  const transcript = transcriptInput?.value?.trim() || "";
  const questionsText = questionsInput?.value?.trim() || "";
  const title = titleInput?.value?.trim() || file?.name?.replace(/\.[^.]+$/, "") || "";

  if (!file) {
    showToast("请先选择一个音频文件");
    return;
  }

  const objectUrl = URL.createObjectURL(file);
  const probe = new Audio();
  probe.preload = "metadata";
  let settled = false;
  const runUpload = async (duration) => {
    const formData = new FormData();
    formData.append("audio", file, file.name);
    formData.append("transcript", transcript);
    formData.append("questions", questionsText);
    formData.append("duration", String(duration));
    formData.append("title", title);

    let response;
    try {
      response = await fetch("/api/materials", { method: "POST", body: formData });
    } catch {
      if (transcript.length < 8) {
        URL.revokeObjectURL(objectUrl);
        showToast("后端未连接，无法自动转录；请启动后端或填写原文后重试");
        return;
      }
      showToast("后端未连接，已切换到本地预览模式");
      startCustomSession({ url: objectUrl, duration, transcript, questionsText, title });
      return;
    }

    let payload = {};
    try {
      payload = await response.json();
    } catch {
      payload = {};
    }
    if (!response.ok) {
      URL.revokeObjectURL(objectUrl);
      showToast(payload.error || "上传失败，请检查音频文件后重试");
      return;
    }
    URL.revokeObjectURL(objectUrl);
    backendOnline = true;
    await refreshMaterialCatalog();
    applyMaterialToSession(payload);
    const pending = ["queued", "processing"].includes(payload.processing?.status);
    showToast(pending
      ? `已上传「${payload.title}」，正在自动转录并出题`
      : `已上传并保存「${payload.title}」，共 ${payload.sentences?.length || 0} 句`);
  };

  const handleError = () => {
    if (settled) return;
    settled = true;
    URL.revokeObjectURL(objectUrl);
    showToast("无法读取这个音频文件，请换一个 mp3、m4a 或 wav");
  };
  probe.addEventListener("error", handleError);
  probe.addEventListener("loadedmetadata", () => {
    if (settled) return;
    settled = true;
    const duration = Number.isFinite(probe.duration) && probe.duration > 2 ? probe.duration : 60;
    runUpload(duration);
  });
  probe.src = objectUrl;
  probe.load();
}

function startCustomSession({ url, duration, transcript, questionsText, title }) {
  const texts = splitTranscript(transcript);
  if (!texts.length) {
    showToast("没有从原文中解析出完整句子");
    return;
  }
  const sentences = buildCustomSentences(texts, duration);
  const questions = parseCustomQuestions(questionsText, sentences.length);
  state = createInitialState();
  state.material = "custom";
  state.title = title ? `自定义材料 · ${title}` : "自定义精听材料";
  state.tag = "本地导入";
  state.audioSrc = url;
  state.duration = duration;
  state.sentences = sentences;
  state.questions = questions;
  state.wordbook = [];
  state.currentSentence = 0;
  state.maxStep = 1;
  state.step = 1;
  state.startedAt = Date.now();
  state.elapsed = 0;
  state.checked = false;
  closeModal();
  loadSessionAudio();
  renderAll({ resetScroll: true });
  showToast(`已导入 ${sentences.length} 句、${questions.length} 道题，开始盲听`);
}

function splitTranscript(text) {
  const lines = text
    .replace(/\r/g, "")
    .split(/\n+/)
    .map((line) => line.trim())
    .filter(Boolean);
  const pieces = [];
  for (const line of lines) {
    if (line.length < 45) {
      pieces.push(line);
    } else {
      const matches = line.match(/[^.!?。！？]+[.!?。！？]?/g) || [line];
      pieces.push(...matches.map((item) => item.trim()).filter((item) => item.length > 2));
    }
  }
  return pieces.length ? pieces : [text.trim()];
}

function buildCustomSentences(texts, duration) {
  const gap = texts.length > 1 ? Math.min(0.35, duration * 0.04 / (texts.length - 1)) : 0;
  const available = Math.max(1, duration - gap * (texts.length - 1));
  const weights = texts.map((text) => Math.max(18, text.replace(/\W/g, "").length));
  const totalWeight = weights.reduce((sum, value) => sum + value, 0);
  let cursor = 0.08;
  const safeDuration = Math.max(duration, cursor + 1);
  const usable = Math.max(0.8, safeDuration - cursor - 0.12 - gap * (texts.length - 1));
  return texts.map((text, index) => {
    const span = (weights[index] / totalWeight) * usable;
    const start = cursor;
    const end = Math.min(safeDuration, start + span);
    cursor = end + gap;
    return buildCustomSentence(text, index, start, end);
  });
}

function buildCustomSentence(text, index, start, end) {
  const tokens = tokenizeText(text).map(cleanWord).filter(Boolean);
  const annotations = detectRuleAnnotations(tokens).map((annotation, annotationIndex) => ({
    ...annotation,
    uid: `custom-${index}-${annotationIndex}`,
    id: `rule-${annotationIndex}`
  }));
  return {
    id: `S${String(index + 1).padStart(2, "0")}`,
    index,
    text,
    start: Math.round(start * 100) / 100,
    end: Math.round(end * 100) / 100,
    ipa: "音标将在离线强制对齐与发音词典处理后补全。",
    syllables: tokens.slice(0, 10).map((word) => word),
    stress: [],
    soundPoints: [
      "已用本地规则扫描相邻词边界，优先提示辅元连读、功能词弱读、h 脱落和常见缩读。",
      "浏览器原型不生成确定性音素结论；带“疑似”的标注需要结合原音频确认。"
    ],
    contrast: {
      heard: "按单词逐个清楚的读法",
      actual: "以音频中实际发生的弱读、连读和失去爆破为准"
    },
    annotations,
    vocab: []
  };
}

function detectRuleAnnotations(tokens) {
  const weakWords = new Set(["and", "of", "to", "for", "can", "from", "at", "as", "that", "was", "were", "a", "the"]);
  const hWords = new Set(["him", "her", "his", "he"]);
  const vowels = /^[aeiou]/i;
  const consonantEnd = /[bcdfghjklmnpqrstvwxyz]$/i;
  const results = [];
  const used = new Set();

  for (let index = 0; index < tokens.length - 1 && results.length < 5; index += 1) {
    if (used.has(index)) continue;
    const left = tokens[index];
    const right = tokens[index + 1];
    if (!left || !right) continue;
    let item = null;

    if (left === "going" && right === "to") {
      item = {
        after: left,
        afterIndex: index,
        title: "going + to",
        type: "缩读与同化",
        desc: "going to 在口语里常压缩成一个更短的双音节形式。",
        sound: "/ˈɡoʊɪŋ tə/ → 接近 /ˈɡɔnə/"
      };
    } else if (consonantEnd.test(left) && hWords.has(right)) {
      item = {
        after: left,
        afterIndex: index,
        title: `${left} + ${right}`,
        type: "h 音脱落",
        desc: `${right} 开头的 /h/ 在快速口语中常变弱，和前面的辅音黏在一起。`,
        sound: `${left} + ${right} → 去掉 /h/ 后连读`
      };
    } else if (consonantEnd.test(left) && vowels.test(right)) {
      item = {
        after: left,
        afterIndex: index,
        title: `${left} + ${right}`,
        type: "辅音+元音连读",
        desc: `${left} 的词尾辅音接到 ${right} 的开头元音上，两个词之间不留停顿。`,
        sound: `${left} / ${right} → 词尾辅音滑动到下一词`
      };
    } else if (weakWords.has(right)) {
      item = {
        after: left,
        afterIndex: index,
        title: `${left} + ${right}`,
        type: "功能词弱读",
        desc: `${right} 是常见功能词，在自然语流里通常轻读，元音中心化。`,
        sound: `${right} 弱化为 /ə/ 或 /ɪ/`
      };
    }

    if (item) {
      results.push(item);
      used.add(index);
      used.add(index + 1);
    }
  }
  return results;
}

function parseCustomQuestions(text, sentenceCount) {
  if (!text) return [];
  const questions = [];
  text.split(/\n+/).forEach((line, index) => {
    const parts = line.split("|").map((part) => part.trim());
    if (parts.length < 7) return;
    const answerIndex = "ABCD".indexOf((parts[5] || "").toUpperCase());
    const evidence = Math.max(0, Math.min(sentenceCount - 1, Number(parts[6]) - 1));
    if (!parts[0] || answerIndex < 0 || !Number.isFinite(evidence)) return;
    questions.push({
      id: `custom-q${index + 1}`,
      type: "自定义题目",
      stem: parts[0],
      options: parts.slice(1, 5).map((option) => option.replace(/^[A-D][.、:\s]+/i, "")),
      answer: answerIndex,
      evidence,
      explanation: "请结合依据句核对答案；正式版会在这里展示题干、选项与原文的同义替换。",
      replacements: [],
      signals: []
    });
  });
  return questions;
}

function resetSession() {
  const snapshot = {
    material: state.material,
    materialId: state.materialId,
    title: state.title,
    tag: state.tag,
    audioSrc: state.audioSrc,
    duration: state.duration,
    sentences: state.sentences,
    questions: state.questions,
    wordbook: state.wordbook
  };
  audio.pause();
  state = createInitialState();
  if (snapshot.material !== "demo") {
    state.material = snapshot.material;
    state.materialId = snapshot.materialId;
    state.title = snapshot.title;
    state.tag = snapshot.tag;
    state.audioSrc = snapshot.audioSrc;
    state.duration = snapshot.duration;
    state.sentences = snapshot.sentences;
    state.questions = snapshot.questions;
    state.wordbook = snapshot.wordbook;
  }
  loadSessionAudio();
  renderAll({ resetScroll: true });
  showToast(snapshot.material === "demo" ? "已重置，重新开始本套题" : "已重置，练习进度已清空");
}

function exportRecapImage() {
  const canvas = document.createElement("canvas");
  canvas.width = 1080;
  canvas.height = 1440;
  const ctx = canvas.getContext("2d");
  if (!ctx) {
    showToast("浏览器不支持导出图片");
    return;
  }

  ctx.fillStyle = "#f2efe6";
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  const gradient = ctx.createLinearGradient(0, 0, 1080, 580);
  gradient.addColorStop(0, "#183b30");
  gradient.addColorStop(1, "#0f2a23");
  ctx.fillStyle = gradient;
  ctx.beginPath();
  roundedRect(ctx, 54, 54, 972, 520, 34);
  ctx.fill();

  ctx.fillStyle = "rgba(217,255,104,.18)";
  ctx.beginPath();
  ctx.arc(965, 105, 170, 0, Math.PI * 2);
  ctx.fill();

  ctx.fillStyle = "#d9ff68";
  ctx.font = '700 20px "Microsoft YaHei", sans-serif';
  ctx.fillText("TINGDIAN · 精听复盘卡", 96, 116);

  ctx.fillStyle = "#ffffff";
  ctx.font = '700 54px "Microsoft YaHei", sans-serif';
  ctx.fillText("把听不出来的地方，", 96, 202);
  ctx.fillText("真正听出来。", 96, 274);

  ctx.fillStyle = "rgba(255,255,255,.62)";
  ctx.font = '400 22px "Microsoft YaHei", sans-serif';
  const intro = wrapCanvasText(ctx, state.title, 560);
  ctx.fillText(intro.slice(0, 1)[0] || "", 96, 322);

  const elapsed = state.elapsed || Math.floor((Date.now() - state.startedAt) / 1000);
  const accuracy = state.questions.length ? `${Math.round((questionCorrectCount() / state.questions.length) * 100)}%` : "—";
  const stats = [
    [formatTime(elapsed), "本次用时"],
    [String(state.stuck.size), "定位卡点句"],
    [String(state.wordbook.length), "本套生词"],
    [accuracy, "盲听正确率"]
  ];
  stats.forEach(([value, label], index) => {
    const x = 96 + index * 226;
    ctx.fillStyle = "rgba(255,255,255,.08)";
    ctx.beginPath();
    roundedRect(ctx, x, 382, 204, 122, 20);
    ctx.fill();
    ctx.strokeStyle = "rgba(255,255,255,.1)";
    ctx.lineWidth = 2;
    ctx.stroke();
    ctx.fillStyle = "#d9ff68";
    ctx.font = '700 42px Georgia, "Microsoft YaHei", serif';
    ctx.fillText(value, x + 20, 440);
    ctx.fillStyle = "rgba(255,255,255,.6)";
    ctx.font = '600 18px "Microsoft YaHei", sans-serif';
    ctx.fillText(label, x + 20, 478);
  });

  drawCanvasSectionTitle(ctx, "01 / 考点词与同义替换", 74, 622);
  ctx.fillStyle = "#fffdf8";
  ctx.strokeStyle = "#dedacf";
  ctx.lineWidth = 2;
  ctx.beginPath();
  roundedRect(ctx, 54, 650, 972, 326, 28);
  ctx.fill();
  ctx.stroke();

  const replacements = getAllReplacements().slice(0, 3);
  if (replacements.length) {
    replacements.forEach((item, index) => {
      const y = 696 + index * 88;
      ctx.fillStyle = "#f8f5ed";
      ctx.beginPath();
      roundedRect(ctx, 82, y - 34, 916, 68, 16);
      ctx.fill();
      ctx.fillStyle = "#75807b";
      ctx.font = '600 16px "Microsoft YaHei", sans-serif';
      ctx.fillText(item.kind, 102, y - 6);
      ctx.fillStyle = "#183029";
      ctx.font = '600 25px Georgia, "Microsoft YaHei", serif';
      ctx.fillText(fitCanvasText(ctx, item.from, 350), 102, y + 24);
      ctx.fillStyle = "#ff7048";
      ctx.font = '700 26px Georgia, serif';
      ctx.fillText("→", 474, y + 23);
      ctx.fillStyle = "#1f6344";
      ctx.font = '700 25px Georgia, "Microsoft YaHei", serif';
      ctx.fillText(fitCanvasText(ctx, item.to, 430), 520, y + 24);
    });
  } else {
    ctx.fillStyle = "#75807b";
    ctx.font = '500 23px "Microsoft YaHei", sans-serif';
    ctx.fillText("本次材料为无题目模式，没有同义替换记录。", 92, 750);
  }

  drawCanvasSectionTitle(ctx, "02 / 最难的三句话", 74, 1030);
  ctx.fillStyle = "#fffdf8";
  ctx.strokeStyle = "#dedacf";
  ctx.beginPath();
  roundedRect(ctx, 54, 1058, 972, 286, 28);
  ctx.fill();
  ctx.stroke();

  const hardest = getHardestSentences().slice(0, 3);
  let yCursor = 1110;
  hardest.forEach((index, order) => {
    const sentence = getSentence(index);
    ctx.fillStyle = "#ff7048";
    ctx.font = '700 18px Georgia, serif';
    ctx.fillText(`#${order + 1}  S${String(index + 1).padStart(2, "0")}`, 88, yCursor);
    ctx.fillStyle = "#183029";
    ctx.font = '600 22px Georgia, "Microsoft YaHei", serif';
    const lines = wrapCanvasText(ctx, sentence.text, 840).slice(0, 2);
    lines.forEach((line, lineIndex) => ctx.fillText(line, 204, yCursor + lineIndex * 28));
    yCursor += lines.length > 1 ? 82 : 60;
  });

  ctx.fillStyle = "#75807b";
  ctx.font = '500 18px "Microsoft YaHei", sans-serif';
  ctx.fillText("听点 TINGDIAN · 四六级听力精听助手", 74, 1390);
  ctx.textAlign = "right";
  ctx.fillText(new Date().toLocaleDateString("zh-CN"), 1006, 1390);
  ctx.textAlign = "left";

  canvas.toBlob((blob) => {
    if (!blob) {
      showToast("图片生成失败，请重试");
      return;
    }
    const link = document.createElement("a");
    link.href = URL.createObjectURL(blob);
    link.download = `听点复盘卡-${new Date().toISOString().slice(0, 10)}.png`;
    document.body.appendChild(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(link.href), 2000);
    showToast("复盘卡图片已导出");
  }, "image/png");
}

function roundedRect(ctx, x, y, width, height, radius) {
  const r = Math.min(radius, width / 2, height / 2);
  ctx.moveTo(x + r, y);
  ctx.arcTo(x + width, y, x + width, y + height, r);
  ctx.arcTo(x + width, y + height, x, y + height, r);
  ctx.arcTo(x, y + height, x, y, r);
  ctx.arcTo(x, y, x + width, y, r);
  ctx.closePath();
}

function drawCanvasSectionTitle(ctx, text, x, y) {
  ctx.fillStyle = "#75807b";
  ctx.font = '700 18px "Microsoft YaHei", sans-serif';
  ctx.fillText(text, x, y);
}

function wrapCanvasText(ctx, text, maxWidth) {
  const chars = Array.from(String(text));
  const lines = [];
  let line = "";
  for (const char of chars) {
    const candidate = line + char;
    if (ctx.measureText(candidate).width > maxWidth && line) {
      lines.push(line.trim());
      line = char.trimStart();
    } else {
      line = candidate;
    }
  }
  if (line) lines.push(line.trim());
  return lines;
}

function fitCanvasText(ctx, text, maxWidth) {
  if (ctx.measureText(text).width <= maxWidth) return text;
  let output = text;
  while (output.length > 3 && ctx.measureText(`${output}…`).width > maxWidth) {
    output = output.slice(0, -1);
  }
  return `${output}…`;
}

bootstrap();
