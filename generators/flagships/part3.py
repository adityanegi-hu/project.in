"""
Curated Flagship Engineering Guides — Part 3
Domains: Mobile Flutter, Blockchain & Web3, Cybersecurity & Cloud (9 projects).
"""

FLAGSHIPS_PART3 = {
    "mobile-01": {
        "overview_paragraphs": [
            "Building a responsive Flutter engineering unit converter and counter app introduces declarative Material 3 UI state management, clean separation between pure conversion math and Widget trees, and immediate real-time recomputation as the user types or swaps source/target units.",
            "Separating conversion formulas into a pure unit-tested Dart helper class lets students validate edge cases (negative Kelvin guards, floating-point precision formatting, zero-division checks) with flutter test independently of device emulators."
        ],
        "objectives": [
            "Implement Material 3 segmented category tabs (Length, Temperature, Energy, Pressure) with bidirectional live unit swapping.",
            "Keep business math inside a pure UnitConverter Dart class separate from StatefulWidget presentation.",
            "Format outputs cleanly without ugly trailing zeros and handle invalid/empty TextEditingController input gracefully.",
            "Verify widget interaction and conversion math using flutter test."
        ],
        "existing_issues": [
            "Embedding hardcoded if/else conversion chains directly inside setState() makes code brittle and untestable.",
            "Calling double.parse(controller.text) without tryParse crashes the Flutter UI with FormatException when the user clears the input box.",
            "Forgetting to dispose TextEditingController instances leaks listeners across screen navigations."
        ],
        "proposed_advantages": [
            "Zero-crash double.tryParse handling with live validation feedback.",
            "Pure Dart conversion engine runs identically in unit tests, Android, iOS, and Flutter Web.",
            "One-tap Swap Units button reverses conversion direction immediately."
        ],
        "setup_steps": [
            "Install Flutter SDK 3.19+ and verify with flutter doctor",
            "Create project & copy lib/main.dart and lib/unit_converter.dart",
            "Run flutter test to verify conversion accuracy and flutter run to launch on emulator or Chrome"
        ],
        "tradeoffs": [
            "Ephemeral StatefulWidget state is ideal for a lightweight utility screen; adding saved conversion presets or multi-screen history pairs naturally with Riverpod or SharedPreferences.",
            "IEEE-754 doubles handle engineering unit precision well; formatting with toStringAsPrecision / trailing-zero trimming keeps output readable."
        ],
        "system_requirements": {
            "hardware": "4 GB+ RAM (8 GB recommended for Android Emulator)",
            "software": "Flutter SDK 3.19+, Dart 3.3+, Android Studio / VS Code"
        },
        "codeFiles": [
            {
                "filename": "lib/unit_converter.dart",
                "language": "dart",
                "code": '''enum UnitCategory { length, temperature, pressure }

class UnitConverter {
  static const Map<String, double> _lengthMeters = {
    'm': 1.0,
    'km': 1000.0,
    'cm': 0.01,
    'inch': 0.0254,
    'ft': 0.3048,
  };

  static const Map<String, double> _pressurePascals = {
    'Pa': 1.0,
    'kPa': 1000.0,
    'bar': 100000.0,
    'psi': 6894.757,
  };

  static double convert(UnitCategory cat, double value, String from, String to) {
    if (from == to) return value;
    switch (cat) {
      case UnitCategory.length:
        return (value * _lengthMeters[from]!) / _lengthMeters[to]!;
      case UnitCategory.pressure:
        return (value * _pressurePascals[from]!) / _pressurePascals[to]!;
      case UnitCategory.temperature:
        final celsius = switch (from) {
          'C' => value,
          'F' => (value - 32.0) * 5.0 / 9.0,
          'K' => value - 273.15,
          _ => throw ArgumentError('Unsupported unit $from'),
        };
        return switch (to) {
          'C' => celsius,
          'F' => (celsius * 9.0 / 5.0) + 32.0,
          'K' => celsius + 273.15,
          _ => throw ArgumentError('Unsupported unit $to'),
        };
    }
  }
}
'''
            },
            {
                "filename": "lib/main.dart",
                "language": "dart",
                "code": '''import 'package:flutter/material.dart';
import 'unit_converter.dart';

void main() => runApp(const MaterialApp(home: ConverterHome()));

class ConverterHome extends StatefulWidget {
  const ConverterHome({super.key});
  @override
  State<ConverterHome> createState() => _ConverterHomeState();
}

class _ConverterHomeState extends State<ConverterHome> {
  final _inputCtrl = TextEditingController(text: '100');
  UnitCategory _cat = UnitCategory.length;
  String _from = 'cm';
  String _to = 'm';

  @override
  void dispose() {
    _inputCtrl.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final parsed = double.tryParse(_inputCtrl.text.trim());
    final output = parsed == null
        ? 'Enter a valid number'
        : UnitConverter.convert(_cat, parsed, _from, _to).toStringAsFixed(4);

    return Scaffold(
      appBar: AppBar(title: const Text('Engineering Unit Converter')),
      body: Padding(
        padding: const EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            TextField(
              controller: _inputCtrl,
              keyboardType: const TextInputType.numberWithOptions(decimal: true, signed: true),
              decoration: const InputDecoration(labelText: 'Input Value', border: OutlineInputBorder()),
              onChanged: (_) => setState(() {}),
            ),
            const SizedBox(height: 16),
            Text('Result ($_from -> $_to): $output', style: Theme.of(context).textTheme.headlineSmall),
          ],
        ),
      ),
    );
  }
}
'''
            },
            {"filename": "README.md", "language": "markdown", "code": "# Engineering Unit Converter (Flutter)\nMaterial 3 Flutter utility with pure Dart conversion engine and null-safe input parsing."}
        ],
        "vivaQuestions": [
            {
                "question": "Why must TextEditingController be disposed inside State.dispose()?",
                "answer": "TextEditingController attaches ChangeNotifier listeners to editable text state. Failing to call dispose() when a StatefulWidget leaves the widget tree leaks memory and keeps callbacks alive."
            },
            {
                "question": "Why separate UnitConverter math into a pure Dart class outside the Widget build method?",
                "answer": "Pure Dart functions run in milliseconds via flutter test without booting a widget tree or emulator, making boundary cases like temperature conversions trivial to verify."
            },
            {
                "question": "What is the difference between StatelessWidget and StatefulWidget in Flutter?",
                "answer": "StatelessWidget holds immutable configuration and rebuilds only when parent inputs change. StatefulWidget pairs a widget with a persistent State object that triggers rebuilds via setState()."
            }
        ],
        "slides": [
            ("Engineering Unit Converter in Flutter", "Material 3 declarative UI with testable pure-Dart math"),
            ("Motivation & Mobile UX", "Instant offline unit math for lab and field engineering students"),
            ("Clean Separation of Concerns", "Decoupling UnitConverter formulas from Widget tree state"),
            ("Material 3 UI Design", "Segmented categories, live input listeners, and unit swap action"),
            ("Affine vs Multiplicative Math", "Handling Celsius/Fahrenheit/Kelvin baselines accurately"),
            ("Input Safety & Lifecycle", "double.tryParse guards and proper TextEditingController disposal"),
            ("Cross-Platform Compilation", "Single Dart codebase targeting Android, iOS, and Web"),
            ("Unit Testing Strategy", "Validating conversions via fast flutter test assertions"),
            ("Live Emulator Demo", "Switching categories and verifying instant reactive updates"),
            ("Future Scope", "Custom compound engineering formulas and SharedPreferences history")
        ]
    },

    "mobile-15": {
        "overview_paragraphs": [
            "An offline mobile music player that continues playing smoothly when the screen locks or the user switches apps cannot rely on a basic foreground AudioPlayer widget—Android kills background UI isolates unless audio runs inside a foreground MediaSession service. Combining Flutter's just_audio engine with audio_service exposes native lock-screen controls, notification transport buttons, and Bluetooth headset play/pause events.",
            "Audio focus handling ensures playback pauses automatically during incoming phone calls or navigation voice prompts and ducks volume cleanly instead of talking over other apps."
        ],
        "objectives": [
            "Build a persistent background AudioHandler extending audio_service's BaseAudioHandler backed by a just_audio ConcatenatingAudioSource playlist.",
            "Sync real-time playback position streams cleanly to the Flutter seekbar using StreamBuilder without polling timers.",
            "Handle Android AudioFocus interruptions (phone calls, headphones unplugged) and expose lock-screen MediaNotification controls.",
            "Add a multi-band AndroidEqualizer pipeline attached to the audio session."
        ],
        "existing_issues": [
            "Playing audio inside a normal StatefulWidget stops abruptly when Android reclaims background memory or ignores lock-screen media buttons.",
            "Pulling raw position with Timer.periodic wastes CPU and causes seekbar thumb jitter while the user drags.",
            "Ignoring headphone unplug (ACTION_AUDIO_BECOMING_NOISY) blasts music through the phone speaker in public."
        ],
        "proposed_advantages": [
            "OS-native MediaSession integration keeps playback alive in a compliant foreground notification service.",
            "Reactive RxDart/StreamBuilder position binding updates the UI smoothly only while mounted.",
            "Hardware-accelerated just_audio equalizer adjusts 5 frequency bands in real time."
        ],
        "setup_steps": [
            "Add dependencies in pubspec.yaml: just_audio, audio_service, rxdart",
            "Declare FOREGROUND_SERVICE_MEDIA_PLAYBACK and WAKE_LOCK permissions plus AudioServiceActivity in AndroidManifest.xml",
            "Run flutter run on a physical Android device to verify lock-screen controls and equalizer bands"
        ],
        "tradeoffs": [
            "just_audio's built-in AndroidEqualizer uses Android's native AudioEffect API; iOS AVAudioEngine requires custom EQ nodes if cross-platform EQ parity is needed.",
            "Scanning local MP3/FLAC metadata across Android 13+ requires scoped READ_MEDIA_AUDIO runtime permissions instead of legacy WRITE_EXTERNAL_STORAGE."
        ],
        "system_requirements": {
            "hardware": "Android / iOS physical device or emulator with 4 GB+ RAM",
            "software": "Flutter 3.19+, just_audio, audio_service, Android SDK 33+"
        },
        "codeFiles": [
            {
                "filename": "lib/audio_handler.dart",
                "language": "dart",
                "code": '''import 'package:audio_service/audio_service.dart';
import 'package:just_audio/just_audio.dart';

class OfflineAudioHandler extends BaseAudioHandler with QueueHandler, SeekHandler {
  final AudioPlayer _player;
  final AndroidEqualizer equalizer;

  OfflineAudioHandler._(this._player, this.equalizer) {
    _player.playbackEventStream.map(_transformEvent).pipe(playbackState);
  }

  static Future<OfflineAudioHandler> create() async {
    final eq = AndroidEqualizer();
    final player = AudioPlayer(audioPipeline: AudioPipeline(androidAudioEffects: [eq]));
    return OfflineAudioHandler._(player, eq);
  }

  Future<void> loadPlaylist(List<MediaItem> items) async {
    queue.add(items);
    final sources = items
        .map((item) => AudioSource.uri(Uri.file(item.id), tag: item))
        .toList();
    await _player.setAudioSource(ConcatenatingAudioSource(children: sources));
  }

  @override
  Future<void> play() => _player.play();

  @override
  Future<void> pause() => _player.pause();

  @override
  Future<void> seek(Duration position) => _player.seek(position);

  @override
  Future<void> skipToNext() => _player.seekToNext();

  @override
  Future<void> skipToPrevious() => _player.seekToPrevious();

  PlaybackState _transformEvent(PlaybackEvent event) {
    return PlaybackState(
      controls: [
        MediaControl.skipToPrevious,
        if (_player.playing) MediaControl.pause else MediaControl.play,
        MediaControl.skipToNext,
      ],
      systemActions: const {MediaAction.seek, MediaAction.seekForward, MediaAction.seekBackward},
      processingState: const {
        ProcessingState.idle: AudioProcessingState.idle,
        ProcessingState.loading: AudioProcessingState.loading,
        ProcessingState.buffering: AudioProcessingState.buffering,
        ProcessingState.ready: AudioProcessingState.ready,
        ProcessingState.completed: AudioProcessingState.completed,
      }[_player.processingState]!,
      playing: _player.playing,
      updatePosition: _player.position,
      bufferedPosition: _player.bufferedPosition,
      speed: _player.speed,
      queueIndex: event.currentIndex,
    );
  }
}
'''
            },
            {"filename": "README.md", "language": "markdown", "code": "# Offline Music Player (Flutter)\nBackground MediaSession service using just_audio, audio_service, and AndroidEqualizer."}
        ],
        "vivaQuestions": [
            {
                "question": "Why is audio_service needed in addition to just_audio for background playback?",
                "answer": "just_audio handles decoding and playback, but Android suspends standard background Activity threads when the screen turns off. audio_service wraps playback in an Android Foreground Service bound to MediaSession, preserving playback and lock-screen controls."
            },
            {
                "question": "How should the seekbar avoid jumping back while the user is dragging the slider thumb?",
                "answer": "Store a temporary _dragValue in local UI state during Slider.onChangeStart/onChanged, render that value while dragging, and issue audioHandler.seek() only in onChangeEnd."
            },
            {
                "question": "What permission change did Android 13 (API 33) introduce for local music files?",
                "answer": "Android 13 replaced broad READ_EXTERNAL_STORAGE with granular media permissions—specifically READ_MEDIA_AUDIO for scanning local audio tracks."
            }
        ],
        "slides": [
            ("Offline Music Player with Equalizer", "Background MediaSession playback with just_audio & audio_service"),
            ("Background Audio Challenges", "Why naive foreground audio players die on screen lock"),
            ("Service Architecture", "Flutter UI <-> AudioHandler Foreground Service <-> ExoPlayer"),
            ("Playlist & Queue Pipeline", "Gapless ConcatenatingAudioSource track transitions"),
            ("Lock-Screen Media Controls", "Mapping PlaybackEvent streams to OS MediaControl notifications"),
            ("Reactive Seekbar Sync", "Smooth position streams without polling timer jitter"),
            ("5-Band Equalizer Pipeline", "Attaching AndroidEqualizer inside AudioPipeline"),
            ("AudioFocus & Interruptions", "Pausing automatically on phone calls and Bluetooth disconnects"),
            ("Android 13+ Scoped Storage", "Handling READ_MEDIA_AUDIO runtime permissions"),
            ("Future Scope", "ReplayGain normalization, gapless crossfade, and CarPlay/Android Auto")
        ]
    },

    "mobile-27": {
        "overview_paragraphs": [
            "A production-grade mobile e-commerce checkout flow cannot trust the client app's returned payment success callback alone—a modified APK could spoof a 'payment succeeded' flag without actually transferring funds. This architecture pairs a Flutter storefront and Razorpay SDK with a Node.js backend that computes order totals server-side, issues a signed Razorpay Order ID, and verifies the HMAC-SHA256 payment signature before marking an order PAID.",
            "Real-time order tracking updates status stages (PLACED -> PACKED -> SHIPPED -> DELIVERED) via MongoDB and WebSocket/polling notifications so buyers see live fulfillment progress."
        ],
        "objectives": [
            "Compute cart prices and taxes strictly on the Node.js server from authoritative product catalog records—never trusting client-submitted totals.",
            "Create a Razorpay order via server-side API keys and pass only the public key_id + order_id to Flutter's razorpay_flutter checkout sheet.",
            "Verify payment authenticity on POST /api/payments/verify using constant-time HMAC-SHA256 verification of order_id + '|' + payment_id.",
            "Persist order fulfillment state transitions with audit timestamps and live order tracking."
        ],
        "existing_issues": [
            "Accepting totalAmount directly from a mobile JSON body allows attackers to purchase items for Rs. 1 by intercepting HTTP requests.",
            "Marking an order PAID on the client success callback without server HMAC verification exposes the store to forged payment completions.",
            "Embedding Razorpay secret keys inside Flutter Dart code leaks merchant credentials to anyone decompiling the APK."
        ],
        "proposed_advantages": [
            "Merchant key_secret stays strictly on the Node.js backend; Flutter receives only order_id.",
            "Constant-time crypto.timingSafeEqual prevents signature timing side-channel leaks.",
            "Idempotent webhook + /verify handling ensures orders are never marked paid twice."
        ],
        "setup_steps": [
            "Create a Razorpay Test Mode account and export RAZORPAY_KEY_ID and RAZORPAY_KEY_SECRET in backend/.env",
            "Start Node.js backend: cd backend && npm install && node server.js",
            "Point Flutter ApiClient baseUrl to your local server IP and run flutter run in test mode"
        ],
        "tradeoffs": [
            "Client /verify gives instant UI confirmation, while server-to-server Razorpay Webhooks guarantee order settlement even if the buyer's phone loses internet right after paying in UPI.",
            "Storing prices in integer minor units (paise = INR * 100) avoids floating-point rounding bugs in gateway APIs."
        ],
        "system_requirements": {
            "hardware": "4 GB+ RAM",
            "software": "Flutter 3.19+, Node.js 18+, MongoDB, razorpay_flutter, razorpay npm SDK"
        },
        "codeFiles": [
            {
                "filename": "backend/payment_controller.js",
                "language": "javascript",
                "code": '''const crypto = require("crypto");
const express = require("express");
const Razorpay = require("razorpay");

const router = express.Router();
const razorpay = new Razorpay({
  key_id: process.env.RAZORPAY_KEY_ID,
  key_secret: process.env.RAZORPAY_KEY_SECRET,
});

// Authoritative server-side catalog prices in paise (1 INR = 100 paise)
const CATALOG_PAISE = { "sku-101": 49900, "sku-102": 129900 };

router.post("/create-order", async (req, res) => {
  const { items = [] } = req.body;
  let totalPaise = 0;
  for (const item of items) {
    const unit = CATALOG_PAISE[item.sku];
    if (!unit || item.qty < 1) return res.status(400).json({ error: "Invalid cart item." });
    totalPaise += unit * item.qty;
  }
  const order = await razorpay.orders.create({
    amount: totalPaise,
    currency: "INR",
    receipt: `rcpt_${Date.now()}`,
  });
  res.json({ orderId: order.id, amount: order.amount, currency: order.currency });
});

router.post("/verify", (req, res) => {
  const { razorpay_order_id, razorpay_payment_id, razorpay_signature } = req.body;
  if (!razorpay_order_id || !razorpay_payment_id || !razorpay_signature) {
    return res.status(400).json({ error: "Missing Razorpay verification fields." });
  }

  const expected = crypto
    .createHmac("sha256", process.env.RAZORPAY_KEY_SECRET)
    .update(`${razorpay_order_id}|${razorpay_payment_id}`)
    .digest("hex");

  const valid =
    expected.length === razorpay_signature.length &&
    crypto.timingSafeEqual(Buffer.from(expected), Buffer.from(razorpay_signature));

  if (!valid) return res.status(400).json({ verified: false, error: "Invalid signature" });
  return res.json({ verified: true, orderStatus: "PAID" });
});

module.exports = router;
'''
            },
            {"filename": "README.md", "language": "markdown", "code": "# Flutter E-Commerce with Razorpay Verification\nServer-side price calculation + HMAC-SHA256 signature verification."}
        ],
        "vivaQuestions": [
            {
                "question": "Why must cart totals be computed on the Node.js server instead of passed from the Flutter checkout screen?",
                "answer": "Client requests can be intercepted and modified with tools like Mitmproxy. Computing amounts on the server from authoritative catalog prices ensures an attacker cannot pay Rs. 1 for a Rs. 5,000 item."
            },
            {
                "question": "How does Razorpay signature verification prove payment authenticity?",
                "answer": "Razorpay signs 'razorpay_order_id|razorpay_payment_id' using your secret key_secret via HMAC-SHA256. Since only your backend and Razorpay know key_secret, recomputing the HMAC and comparing with crypto.timingSafeEqual confirms the payment wasn't forged."
            },
            {
                "question": "What happens if the user completes UPI payment and their phone drops offline before Flutter calls /verify?",
                "answer": "That is why production checkouts also listen to asynchronous Razorpay Webhooks (payment.captured) on the backend so the order transitions to PAID reliably regardless of client connectivity."
            }
        ],
        "slides": [
            ("E-Commerce App with Razorpay & Tracking", "Tamper-proof server checkout, HMAC verification, and order status"),
            ("Mobile Payment Vulnerabilities", "Client-side price tampering and spoofed payment callbacks"),
            ("End-to-End Payment Flow", "Flutter Cart -> Server Order -> Razorpay Sheet -> HMAC Verify"),
            ("Authoritative Server Pricing", "Computing integer paise totals from backend catalog records"),
            ("HMAC-SHA256 Verification", "Constant-time timingSafeEqual check protecting merchant integrity"),
            ("Webhook Reliability", "Handling client offline drops after UPI/Card authorization"),
            ("MongoDB Order Lifecycle", "Tracking PLACED -> PACKED -> SHIPPED -> DELIVERED transitions"),
            ("Flutter State & Checkout UI", "Managing razorpay_flutter event listeners cleanly"),
            ("Sandbox Verification", "Testing success, failure, and tampered-signature rejection cases"),
            ("Future Scope", "Push notifications via FCM and multi-warehouse inventory locks")
        ]
    },

    "blockchain-01": {
        "overview_paragraphs": [
            "A SHA-256 Proof-of-Work (PoW) blockchain simulator in Python illustrates the core cryptographic invariants behind distributed ledgers: block chaining via previous_hash links, deterministic SHA-256 block digests over sorted JSON headers, adjustable mining difficulty (leading zeros), and O(N) chain integrity auditing.",
            "By allowing users to intentionally tamper with a historical block's transaction payload and immediately re-run is_chain_valid(), the program demonstrates visually why altering any past record breaks every subsequent block hash unless the attacker re-mines the entire downstream chain."
        ],
        "objectives": [
            "Construct immutable Block records containing index, UTC timestamp, transaction list, nonce, and previous_hash.",
            "Implement deterministic SHA-256 hashing using json.dumps(..., sort_keys=True) so key insertion order never changes block digests.",
            "Mine blocks by incrementing nonce until the SHA-256 hex digest begins with difficulty leading zeros.",
            "Provide an audit function verifying both recalculated block hashes and consecutive previous_hash links."
        ],
        "existing_issues": [
            "Hashing Python dicts without sort_keys=True produces different SHA-256 digests across runs or Python versions.",
            "Checking only b.hash == b.compute_hash() without verifying b.previous_hash == prev.hash misses chain-fork tampering.",
            "Allowing mutable reference aliasing of transaction lists lets callers mutate blocks in place after mining."
        ],
        "proposed_advantages": [
            "Canonical JSON serialization guarantees identical digests across platforms.",
            "Clear CLI demonstration shows mining time scaling exponentially with difficulty (leading hex zeros).",
            "Zero external dependencies—uses Python standard library hashlib, json, and time."
        ],
        "setup_steps": [
            "Ensure Python 3.10+ is installed",
            "Run python blockchain.py to mine 3 blocks, print hashes, verify chain validity, and test tamper detection"
        ],
        "tradeoffs": [
            "Single-node PoW demonstrates hash chaining and mining mechanics cleanly; real decentralized networks also require P2P gossip, longest-chain fork resolution, UTXO/account balances, and ECDSA transaction signatures.",
            "Each extra leading hex zero multiplies expected mining work by 16x; keeping difficulty=4 keeps classroom demos under ~1 second."
        ],
        "system_requirements": {
            "hardware": "Any PC/Laptop with Python 3.10+",
            "software": "Python 3.10+ Standard Library (hashlib, json, time)"
        },
        "codeFiles": [
            {
                "filename": "blockchain.py",
                "language": "python",
                "code": '''import hashlib
import json
import time
from dataclasses import dataclass, field


@dataclass
class Block:
    index: int
    transactions: list[dict]
    previous_hash: str
    timestamp: float = field(default_factory=time.time)
    nonce: int = 0
    hash: str = ""

    def compute_hash(self) -> str:
        header = {
            "index": self.index,
            "transactions": self.transactions,
            "previous_hash": self.previous_hash,
            "timestamp": self.timestamp,
            "nonce": self.nonce,
        }
        encoded = json.dumps(header, sort_keys=True, separators=(",", ":")).encode("utf-8")
        return hashlib.sha256(encoded).hexdigest()

    def mine(self, difficulty: int) -> str:
        prefix = "0" * difficulty
        self.hash = self.compute_hash()
        while not self.hash.startswith(prefix):
            self.nonce += 1
            self.hash = self.compute_hash()
        return self.hash


class Blockchain:
    def __init__(self, difficulty: int = 4):
        self.difficulty = difficulty
        self.chain: list[Block] = []
        genesis = Block(index=0, transactions=[{"note": "Genesis Block"}], previous_hash="0" * 64)
        genesis.mine(self.difficulty)
        self.chain.append(genesis)

    def add_block(self, transactions: list[dict]) -> Block:
        prev = self.chain[-1]
        block = Block(index=len(self.chain), transactions=transactions, previous_hash=prev.hash)
        block.mine(self.difficulty)
        self.chain.append(block)
        return block

    def is_valid(self) -> tuple[bool, str]:
        prefix = "0" * self.difficulty
        for i in range(1, len(self.chain)):
            curr, prev = self.chain[i], self.chain[i - 1]
            if curr.hash != curr.compute_hash():
                return False, f"Block #{curr.index} hash mismatch (payload tampered)."
            if curr.previous_hash != prev.hash:
                return False, f"Block #{curr.index} previous_hash broken."
            if not curr.hash.startswith(prefix):
                return False, f"Block #{curr.index} fails PoW difficulty {self.difficulty}."
        return True, "Blockchain integrity verified."


if __name__ == "__main__":
    bc = Blockchain(difficulty=4)
    bc.add_block([{"from": "Alice", "to": "Bob", "amount": 25}])
    bc.add_block([{"from": "Bob", "to": "Charlie", "amount": 10}])

    for b in bc.chain:
        print(f"Block #{b.index} | nonce={b.nonce:<6} | hash={b.hash[:20]}...")
    print("Audit 1:", bc.is_valid())

    # Simulate tampering with Block #1
    bc.chain[1].transactions[0]["amount"] = 99999
    print("Audit 2 (after tamper):", bc.is_valid())
'''
            },
            {"filename": "README.md", "language": "markdown", "code": "# SHA-256 Proof-of-Work Blockchain Demo\nRun `python blockchain.py` to mine blocks and observe tamper-detection failure."}
        ],
        "vivaQuestions": [
            {
                "question": "Why is sort_keys=True essential when serializing a block header before SHA-256 hashing?",
                "answer": "Even a single-character reordering of JSON keys completely changes a SHA-256 digest due to the avalanche effect. Canonical sorted serialization guarantees deterministic identical hashes across nodes."
            },
            {
                "question": "If an attacker edits Block #1 and recomputes Block #1's own hash, why does is_valid() still fail?",
                "answer": "Changing Block #1's hash invalidates Block #2's stored previous_hash pointer (and Block #2's PoW hash), forcing an attacker to re-mine Block #1 and every subsequent block faster than the honest network."
            },
            {
                "question": "How does increasing difficulty by 1 hex zero affect average mining attempts?",
                "answer": "Each hex character represents 4 bits (16 possibilities). Requiring one additional leading '0' reduces valid hashes by 16x, multiplying expected nonce trials by 16."
            }
        ],
        "slides": [
            ("SHA-256 Proof-of-Work Blockchain Demo", "Cryptographic hash chaining, nonce mining, and tamper detection"),
            ("Ledger Integrity Problem", "Why mutable central logs fail when trust is distributed"),
            ("Block Anatomy", "Index, timestamp, transactions, previous_hash, nonce, and digest"),
            ("Deterministic Canonical Hashing", "Using sort_keys=True JSON before SHA-256 computation"),
            ("Proof-of-Work Mining Loop", "Searching for nonces yielding leading-zero hash prefixes"),
            ("Exponential Difficulty Scaling", "16^d expected hashes as hex prefix difficulty grows"),
            ("Chain Integrity Verification", "Auditing self-hashes, previous_hash links, and PoW targets"),
            ("Tamper Simulation Results", "Observing cascade hash breakage upon editing historical amounts"),
            ("Live CLI Walkthrough", "Mining Genesis + 2 blocks and running Audit 1 & Audit 2"),
            ("Future Scope", "ECDSA transaction signing, Merkle trees, and P2P HTTP gossip")
        ]
    },

    "blockchain-15": {
        "overview_paragraphs": [
            "On-chain lotteries and raffles cannot use block.timestamp or blockhash(block.number - 1) for randomness: Ethereum validators/miners can bias block timestamps or discard unfavorable blocks (MEV manipulation). This Solidity contract implements a provably fair decentralized lottery powered by Chainlink VRF v2.5 (Verifiable Random Function), which returns a cryptographically verifiable random word alongside an on-chain proof.",
            "Crucially, the contract uses a state machine (OPEN -> CALCULATING_WINNER -> OPEN), Checks-Effects-Interactions ordering, and pull/safe call payouts so reentrancy or concurrent entries during VRF fulfillment are impossible."
        ],
        "objectives": [
            "Integrate Chainlink VRFConsumerBaseV2Plus to request verifiable off-chain randomness fulfilled with an on-chain cryptographic proof.",
            "Prevent entries while VRF randomness is pending using an explicit LotteryState enum guard.",
            "Clear the players array and transition state BEFORE transferring ETH prize funds (Checks-Effects-Interactions pattern).",
            "Write unit tests in Hardhat mocking VRFCoordinatorV2_5Mock to prove winner fairness and revert invariants."
        ],
        "existing_issues": [
            "Using keccak256(abi.encodePacked(block.timestamp, block.prevrandao, players)) is predictable and vulnerable to validator bias on high-value pools.",
            "Sending ETH via transfer() fails against smart-contract wallets that need >2300 gas in receive(), whereas unguarded call() invites reentrancy.",
            "Allowing players to enter after VRF request starts skews modulo indexing against the pending pool."
        ],
        "proposed_advantages": [
            "Cryptographically verifiable Chainlink VRF eliminates miner/admin rigging.",
            "Strict state machine + zero-reentrancy CEI payout flow protects contract ETH.",
            "Deterministic Hardhat local mock testing validates full VRF callback lifecycle before testnet deployment."
        ],
        "setup_steps": [
            "Install Hardhat & Chainlink contracts: npm install --save-dev hardhat @chainlink/contracts",
            "Compile contract: npx hardhat compile",
            "Run local VRF mock test suite: npx hardhat test"
        ],
        "tradeoffs": [
            "Chainlink VRF introduces a small LINK/native subscription fee and 1–3 block fulfillment latency compared to local PRNGs, which is the unavoidable cost of tamper-proof public randomness.",
            "Pushing ETH to a single winner via call{} works when a single address wins; for multi-winner prize splits, a pull-payment withdrawal mapping avoids one reverting recipient blocking others."
        ],
        "system_requirements": {
            "hardware": "4 GB+ RAM",
            "software": "Node.js 18+, Hardhat 2.22+, Solidity 0.8.24, @chainlink/contracts"
        },
        "codeFiles": [
            {
                "filename": "contracts/FairLottery.sol",
                "language": "solidity",
                "code": '''// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import {VRFConsumerBaseV2Plus} from "@chainlink/contracts/src/v0.8/vrf/dev/VRFConsumerBaseV2Plus.sol";
import {VRFV2PlusClient} from "@chainlink/contracts/src/v0.8/vrf/dev/libraries/VRFV2PlusClient.sol";

contract FairLottery is VRFConsumerBaseV2Plus {
    enum LotteryState { OPEN, CALCULATING }

    uint256 public immutable entranceFee;
    uint256 private immutable s_subscriptionId;
    bytes32 private immutable s_keyHash;
    uint32 private constant CALLBACK_GAS_LIMIT = 150_000;

    LotteryState public s_state = LotteryState.OPEN;
    address payable[] public s_players;
    address public s_recentWinner;

    event LotteryEntered(address indexed player);
    event WinnerRequested(uint256 indexed requestId);
    event WinnerPicked(address indexed winner, uint256 prize);

    constructor(
        address vrfCoordinator,
        uint256 subscriptionId,
        bytes32 keyHash,
        uint256 _entranceFee
    ) VRFConsumerBaseV2Plus(vrfCoordinator) {
        s_subscriptionId = subscriptionId;
        s_keyHash = keyHash;
        entranceFee = _entranceFee;
    }

    function enter() external payable {
        require(s_state == LotteryState.OPEN, "Lottery not open");
        require(msg.value >= entranceFee, "Insufficient entrance fee");
        s_players.push(payable(msg.sender));
        emit LotteryEntered(msg.sender);
    }

    function requestWinner() external onlyOwner returns (uint256 requestId) {
        require(s_state == LotteryState.OPEN, "Already calculating");
        require(s_players.length > 0, "No players");
        s_state = LotteryState.CALCULATING;

        requestId = s_vrfCoordinator.requestRandomWords(
            VRFV2PlusClient.RandomWordsRequest({
                keyHash: s_keyHash,
                subId: s_subscriptionId,
                requestConfirmations: 3,
                callbackGasLimit: CALLBACK_GAS_LIMIT,
                numWords: 1,
                extraArgs: VRFV2PlusClient._argsToBytes(VRFV2PlusClient.ExtraArgsV1({nativePayment: false}))
            })
        );
        emit WinnerRequested(requestId);
    }

    function fulfillRandomWords(uint256, uint256[] calldata randomWords) internal override {
        uint256 winnerIdx = randomWords[0] % s_players.length;
        address payable winner = s_players[winnerIdx];
        uint256 prize = address(this).balance;

        // Effects before Interactions (CEI) prevents reentrancy
        s_recentWinner = winner;
        delete s_players;
        s_state = LotteryState.OPEN;
        emit WinnerPicked(winner, prize);

        (bool ok, ) = winner.call{value: prize}("");
        require(ok, "Prize transfer failed");
    }
}
'''
            },
            {"filename": "README.md", "language": "markdown", "code": "# Decentralized Fair Lottery (Chainlink VRF v2.5)\nVerifiably random winner selection with state machine & CEI reentrancy safety."}
        ],
        "vivaQuestions": [
            {
                "question": "Why is keccak256(block.timestamp, block.prevrandao) unsafe for high-stakes Ethereum lotteries?",
                "answer": "Block proposers/validators know the block metadata before publishing and can manipulate timestamps or withhold blocks (MEV) to bias outcomes. Chainlink VRF produces randomness using a secret oracle key and proves correctness on-chain before fulfillRandomWords runs."
            },
            {
                "question": "Why must s_players be cleared and s_state reset to OPEN BEFORE calling winner.call{value: prize}('')?",
                "answer": "If the winning address is a malicious smart contract whose receive() fallback re-enters the lottery before state is updated, it could exploit stale state. Updating all state first follows Checks-Effects-Interactions."
            },
            {
                "question": "Why prefer winner.call{value: prize}('') over winner.transfer(prize)?",
                "answer": "transfer() forwards a hardcoded 2300 gas stipend, which breaks payouts to multisig/smart-contract wallets (like Safe) whose fallback logic needs more than 2300 gas."
            }
        ],
        "slides": [
            ("Decentralized Fair Lottery with Chainlink VRF", "Tamper-proof randomness, CEI payouts, and Hardhat testing"),
            ("The On-Chain Randomness Problem", "Why deterministic EVMs cannot generate secret entropy natively"),
            ("Why blockhash/timestamp Fail", "Validator MEV manipulation and predictable pseudo-random exploits"),
            ("Chainlink VRF v2.5 Flow", "Request -> Off-chain proof generation -> On-chain fulfillRandomWords"),
            ("Contract State Machine", "Locking entries during CALCULATING state to preserve fair index bounds"),
            ("Reentrancy Defense (CEI)", "Resetting s_players and emitting events prior to ETH call{}"),
            ("Gas & Stipend Design", "Why call{} replaces transfer() for smart-contract wallet compatibility"),
            ("Local Mock Verification", "Simulating VRFCoordinatorV2_5Mock callbacks inside Hardhat tests"),
            ("Event Indexing & Frontend", "Listening to WinnerPicked logs cleanly in React/ethers.js"),
            ("Future Scope", "Chainlink Automation cron triggers and pull-based multi-prize splits")
        ]
    },

    "blockchain-27": {
        "overview_paragraphs": [
            "An NFT Marketplace for Digital Art combines immutable ERC-721 ownership and content-addressed IPFS metadata with a non-custodial on-chain escrow/listing contract. Instead of storing multi-megabyte artwork directly on Ethereum (which would cost thousands of dollars in gas), artwork files and ERC-721 JSON metadata are pinned to IPFS via Pinata, and only the immutable ipfs://CID URI is recorded on-chain.",
            "The marketplace contract uses OpenZeppelin's ReentrancyGuard, supports EIP-2981 creator royalties, and checks token approval/ownership strictly before settling atomic ETH-for-NFT swaps."
        ],
        "objectives": [
            "Implement an ERC-721 + ERC721URIStorage + EIP-2981 Royalty NFT contract pinning metadata URIs to IPFS CIDs.",
            "Build a non-custodial Marketplace contract supporting listItem, cancelListing, and atomic buyItem protected by nonReentrant.",
            "Use pull-payment proceeds (withdrawProceeds) so sellers claim ETH safely without a reverting receiver blocking purchases.",
            "Verify minting, listing, royalty splits, and reentrancy resistance in Hardhat."
        ],
        "existing_issues": [
            "Storing NFT artwork URLs on centralized HTTP servers creates link rot whenever a domain expires.",
            "Sending seller proceeds inline inside buyItem allows a malicious seller contract to revert or re-enter during purchase settlement.",
            "Checking msg.value == price without accounting for marketplace fee or royalty splits causes underflow/accounting bugs."
        ],
        "proposed_advantages": [
            "IPFS Content Identifiers (CIDs) cryptographically bind artwork bytes to the on-chain tokenURI.",
            "Pull-payment proceeds + OpenZeppelin ReentrancyGuard eliminate reentrancy and DoS-by-revert vectors.",
            "Non-custodial listings let creators keep NFTs in their own wallet via approve() until sold."
        ],
        "setup_steps": [
            "Install dependencies: npm install --save-dev hardhat @openzeppelin/contracts",
            "Pin artwork + JSON metadata to IPFS via Pinata to obtain ipfs://<CID>",
            "Run npx hardhat test to execute mint, list, royalty payout, and buy tests locally"
        ],
        "tradeoffs": [
            "Non-custodial approve-based listings let owners keep NFTs in their wallet until sale, though the marketplace must re-verify getApproved/isApprovedForAll at buyItem time in case the owner transferred the NFT elsewhere.",
            "IPFS files require pinning (e.g., Pinata/Filecoin) so nodes do not garbage-collect unpinned artwork."
        ],
        "system_requirements": {
            "hardware": "4 GB+ RAM",
            "software": "Node.js 18+, Hardhat, Solidity 0.8.24, @openzeppelin/contracts 5.x"
        },
        "codeFiles": [
            {
                "filename": "contracts/ArtMarketplace.sol",
                "language": "solidity",
                "code": '''// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import {IERC721} from "@openzeppelin/contracts/token/ERC721/IERC721.sol";
import {IERC2981} from "@openzeppelin/contracts/interfaces/IERC2981.sol";
import {IERC165} from "@openzeppelin/contracts/utils/introspection/IERC165.sol";
import {ReentrancyGuard} from "@openzeppelin/contracts/utils/ReentrancyGuard.sol";

contract ArtMarketplace is ReentrancyGuard {
    struct Listing {
        address seller;
        uint256 price;
    }

    mapping(address => mapping(uint256 => Listing)) public listings;
    mapping(address => uint256) public proceeds;

    event Listed(address indexed nft, uint256 indexed tokenId, address indexed seller, uint256 price);
    event Purchased(address indexed nft, uint256 indexed tokenId, address buyer, uint256 price);

    function listItem(address nft, uint256 tokenId, uint256 price) external {
        require(price > 0, "Price must be > 0");
        IERC721 token = IERC721(nft);
        require(token.ownerOf(tokenId) == msg.sender, "Not token owner");
        require(
            token.getApproved(tokenId) == address(this) || token.isApprovedForAll(msg.sender, address(this)),
            "Marketplace not approved"
        );
        listings[nft][tokenId] = Listing({seller: msg.sender, price: price});
        emit Listed(nft, tokenId, msg.sender, price);
    }

    function buyItem(address nft, uint256 tokenId) external payable nonReentrant {
        Listing memory item = listings[nft][tokenId];
        require(item.price > 0, "Not listed");
        require(msg.value == item.price, "Incorrect ETH amount");

        delete listings[nft][tokenId];

        uint256 royaltyAmt = 0;
        address royaltyReceiver = address(0);
        if (IERC165(nft).supportsInterface(type(IERC2981).interfaceId)) {
            (royaltyReceiver, royaltyAmt) = IERC2981(nft).royaltyInfo(tokenId, item.price);
            if (royaltyAmt > item.price) royaltyAmt = 0;
        }

        if (royaltyAmt > 0 && royaltyReceiver != address(0)) {
            proceeds[royaltyReceiver] += royaltyAmt;
        }
        proceeds[item.seller] += (item.price - royaltyAmt);

        IERC721(nft).safeTransferFrom(item.seller, msg.sender, tokenId);
        emit Purchased(nft, tokenId, msg.sender, item.price);
    }

    function withdrawProceeds() external nonReentrant {
        uint256 amt = proceeds[msg.sender];
        require(amt > 0, "No proceeds");
        proceeds[msg.sender] = 0;
        (bool ok, ) = payable(msg.sender).call{value: amt}("");
        require(ok, "Withdraw failed");
    }
}
'''
            },
            {"filename": "README.md", "language": "markdown", "code": "# NFT Marketplace with IPFS & EIP-2981 Royalties\nNon-custodial ERC-721 marketplace using ReentrancyGuard and pull-payment proceeds."}
        ],
        "vivaQuestions": [
            {
                "question": "Why store digital art on IPFS rather than directly inside Ethereum smart-contract storage?",
                "answer": "On-chain EVM storage costs hundreds of thousands of gas per kilobyte—storing a 2 MB PNG on Ethereum mainnet would cost tens of thousands of dollars. IPFS stores files off-chain addressed by cryptographic hash (CID), keeping only the compact ipfs://CID string on-chain."
            },
            {
                "question": "Why does ArtMarketplace use a proceeds[] pull-payment mapping instead of pushing ETH directly to the seller in buyItem?",
                "answer": "If a seller address is a contract that reverts on ETH receipt, inline push payments fail the buyer's transaction or create reentrancy hooks. Accumulating withdrawable proceeds lets sellers withdraw independently with nonReentrant protection."
            },
            {
                "question": "How does EIP-2981 royalty support work safely?",
                "answer": "The marketplace queries ERC165 supportsInterface(IERC2981) and calls royaltyInfo(tokenId, price), clamping the returned royalty amount to <= price so a buggy NFT contract cannot cause arithmetic underflow."
            }
        ],
        "slides": [
            ("NFT Marketplace with IPFS & EIP-2981", "Non-custodial ERC-721 trading, content addressing, and safe proceeds"),
            ("Digital Art Provenance Problem", "Centralized HTTP link rot and lack of verifiable secondary royalties"),
            ("Hybrid On-Chain / IPFS Architecture", "Pinata IPFS media + ERC-721 CID pointers + Marketplace contract"),
            ("Non-Custodial Listing Flow", "Using ERC-721 approvals without locking NFTs inside escrow"),
            ("Atomic Purchase Settlement", "Deleting listing state before safeTransferFrom under nonReentrant"),
            ("EIP-2981 Creator Royalties", "ERC165 introspection and overflow-safe split calculation"),
            ("Pull-Payment Withdrawals", "Isolating ETH transfers inside withdrawProceeds()"),
            ("Frontend Web3 Integration", "Pinata upload, wagmi/ethers signing, and Indexed event feeds"),
            ("Hardhat Security Testing", "Testing zero-price reverts, stale listings, and reentrancy guards"),
            ("Future Scope", "ERC-721A batch minting and off-chain Seaport-style order signatures")
        ]
    },

    "cybersecurity-01": {
        "overview_paragraphs": [
            "A multi-algorithm text encryption utility bridges classical cryptography pedagogy (Caesar shift + frequency analysis cracking) with modern authenticated encryption (AES-256-GCM using PBKDF2-HMAC-SHA256 key derivation). Showing both side by side makes a crucial security lesson concrete: classical substitution ciphers preserve letter-frequency distributions and crack in milliseconds, whereas authenticated AES-GCM guarantees confidentiality and tamper detection.",
            "Every modern ciphertext payload bundles a fresh 16-byte random salt, a fresh 12-byte random GCM nonce, and the GCM authentication tag so reusing a passphrase across two files never leaks identical keystreams."
        ],
        "objectives": [
            "Implement classical Caesar shift encryption/decryption plus an automated chi-squared English frequency-analysis cracker demonstrating why substitution ciphers are insecure.",
            "Implement modern password-based encryption using PBKDF2-HMAC-SHA256 (390,000 iterations) and AES-256-GCM via Python's cryptography library.",
            "Generate fresh os.urandom() salts and nonces on every encryption call and verify authentication tags automatically on decryption.",
            "Provide a clean argparse CLI supporting encrypt, decrypt, and crack-caesar commands."
        ],
        "existing_issues": [
            "Using a hardcoded static AES key or zero IV/nonce leaks identical plaintext prefixes and breaks AES-GCM confidentiality catastrophically.",
            "Using raw ECB mode (AES.MODE_ECB) preserves visual and statistical patterns across identical 16-byte blocks.",
            "Using unauthenticated AES-CBC without an HMAC lets attackers flip plaintext bits undetected (padding-oracle / malleability attacks)."
        ],
        "proposed_advantages": [
            "AES-256-GCM provides AEAD (Authenticated Encryption with Associated Data), catching any single flipped ciphertext byte with InvalidTag.",
            "PBKDF2-HMAC-SHA256 slows brute-force password guessing dramatically.",
            "Included chi-squared Caesar solver demonstrates cryptanalysis empirically in class."
        ],
        "setup_steps": [
            "Install cryptography: pip install cryptography",
            "Encrypt text with AES-GCM: python crypto_tool.py aes-enc --text \"Secret lab report\" --password \"StrongPass!\"",
            "Crack a Caesar ciphertext automatically: python crypto_tool.py caesar-crack --text \"Khoor Zruog\""
        ],
        "tradeoffs": [
            "PBKDF2-HMAC-SHA256 is NIST-standardized and built into cryptography; memory-hard KDFs like Argon2id provide stronger resistance against GPU/ASIC password cracking.",
            "AES-GCM is ultra-fast on CPUs with AES-NI instructions, though it strictly forbids nonce reuse under the same key—random 96-bit nonces paired with per-message random PBKDF2 salts prevent key+nonce collisions."
        ],
        "system_requirements": {
            "hardware": "Any PC/Laptop with 1 GB+ RAM",
            "software": "Python 3.10+, cryptography 42+"
        },
        "codeFiles": [
            {
                "filename": "crypto_tool.py",
                "language": "python",
                "code": '''import argparse
import base64
import os
from collections import Counter
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

ENGLISH_FREQ = {
    'e': 12.7, 't': 9.1, 'a': 8.2, 'o': 7.5, 'i': 7.0, 'n': 6.7, 's': 6.3, 'h': 6.1,
    'r': 6.0, 'd': 4.3, 'l': 4.0, 'c': 2.8, 'u': 2.8, 'm': 2.4, 'w': 2.4, 'f': 2.2,
    'g': 2.0, 'y': 2.0, 'p': 1.9, 'b': 1.5, 'v': 1.0, 'k': 0.8, 'j': 0.15, 'x': 0.15,
    'q': 0.10, 'z': 0.07,
}


def caesar_shift(text: str, shift: int) -> str:
    out = []
    for ch in text:
        if 'a' <= ch <= 'z':
            out.append(chr((ord(ch) - 97 + shift) % 26 + 97))
        elif 'A' <= ch <= 'Z':
            out.append(chr((ord(ch) - 65 + shift) % 26 + 65))
        else:
            out.append(ch)
    return "".join(out)


def crack_caesar(ciphertext: str) -> tuple[int, str]:
    best_shift, best_score, best_plain = 0, float("inf"), ciphertext
    for s in range(26):
        cand = caesar_shift(ciphertext, -s)
        letters = [c.lower() for c in cand if c.isalpha()]
        if not letters:
            return 0, cand
        counts = Counter(letters)
        n = len(letters)
        chi2 = sum(((counts[ch] - (ENGLISH_FREQ[ch] / 100.0) * n) ** 2) / ((ENGLISH_FREQ[ch] / 100.0) * n)
                   for ch in ENGLISH_FREQ)
        if chi2 < best_score:
            best_shift, best_score, best_plain = s, chi2, cand
    return best_shift, best_plain


def _derive_key(password: str, salt: bytes) -> bytes:
    kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=390_000)
    return kdf.derive(password.encode("utf-8"))


def aes_gcm_encrypt(plaintext: str, password: str) -> str:
    salt = os.urandom(16)
    nonce = os.urandom(12)
    key = _derive_key(password, salt)
    ct = AESGCM(key).encrypt(nonce, plaintext.encode("utf-8"), None)
    return base64.urlsafe_b64encode(salt + nonce + ct).decode("ascii")


def aes_gcm_decrypt(token: str, password: str) -> str:
    raw = base64.urlsafe_b64decode(token.encode("ascii"))
    salt, nonce, ct = raw[:16], raw[16:28], raw[28:]
    key = _derive_key(password, salt)
    return AESGCM(key).decrypt(nonce, ct, None).decode("utf-8")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Multi-Algorithm Encryption & Cryptanalysis Tool")
    sub = p.add_subparsers(dest="cmd", required=True)

    c1 = sub.add_parser("caesar-crack")
    c1.add_argument("--text", required=True)

    c2 = sub.add_parser("aes-enc")
    c2.add_argument("--text", required=True)
    c2.add_argument("--password", required=True)

    c3 = sub.add_parser("aes-dec")
    c3.add_argument("--token", required=True)
    c3.add_argument("--password", required=True)

    args = p.parse_args()
    if args.cmd == "caesar-crack":
        shift, plain = crack_caesar(args.text)
        print(f"Detected shift={shift}: {plain}")
    elif args.cmd == "aes-enc":
        print(aes_gcm_encrypt(args.text, args.password))
    elif args.cmd == "aes-dec":
        print(aes_gcm_decrypt(args.token, args.password))
'''
            },
            {"filename": "requirements.txt", "language": "text", "code": "cryptography>=42.0.0\n"},
            {"filename": "README.md", "language": "markdown", "code": "# Multi-Algorithm Text Encryption Tool\nCompares classical Caesar + chi-squared cryptanalysis against PBKDF2 + AES-256-GCM."}
        ],
        "vivaQuestions": [
            {
                "question": "Why is AES-256-GCM preferred over AES-CBC without an HMAC?",
                "answer": "Unauthenticated CBC provides confidentiality only—an attacker can flip ciphertext bytes to alter decrypted plaintext unpredictably or mount padding-oracle attacks. AES-GCM is an AEAD cipher that produces an authentication tag verifying integrity and authenticity before returning plaintext."
            },
            {
                "question": "What goes wrong if you reuse the same nonce with the same AES-GCM key?",
                "answer": "GCM encrypts via CTR mode keystream XOR. Reusing a nonce under the same key lets an attacker XOR two ciphertexts together to cancel out the keystream (recovering P1 XOR P2) and can even expose the GHASH authentication key."
            },
            {
                "question": "How does the Caesar cracker find the key automatically without trying human reading?",
                "answer": "It shifts the ciphertext by all 26 possible offsets and scores each candidate's letter distribution against standard English letter frequencies using a chi-squared statistic; the lowest chi-squared score identifies the plaintext shift."
            }
        ],
        "slides": [
            ("Caesar Cipher & AES-256-GCM Encryption Tool", "From classical frequency cryptanalysis to modern AEAD security"),
            ("Cryptography Motivation", "Comparing toy substitution ciphers against production AEAD standards"),
            ("Classical Caesar & Chi-Squared Attack", "Why 26-key monoalphabetic ciphers crack automatically"),
            ("Key Derivation (PBKDF2-HMAC-SHA256)", "Stretching human passphrases with 390,000 iterations and random 16B salts"),
            ("Authenticated Encryption (AES-256-GCM)", "Confidentiality + 128-bit integrity tag preventing ciphertext tampering"),
            ("Nonce & Salt Packaging", "Self-contained base64 layout: [16B salt | 12B nonce | ciphertext+tag]"),
            ("Common Implementation Traps", "Why ECB mode, zero IVs, and unauthenticated CBC fail"),
            ("CLI Design & Ergonomics", "Subcommands for caesar-crack, aes-enc, and aes-dec"),
            ("Tamper & Audit Demo", "Showing InvalidTag rejection when a single ciphertext byte is altered"),
            ("Future Scope", "Argon2id key derivation and streaming chunked file encryption")
        ]
    },

    "cybersecurity-15": {
        "overview_paragraphs": [
            "An authorized Web Vulnerability Scanner tests staging or sandboxed web endpoints for common injection defects—specifically error-based SQL Injection (SQLi) and reflected Cross-Site Scripting (XSS)—by crawling HTML forms with BeautifulSoup4, injecting benign canary probes, and inspecting responses for unescaped reflections or database error signatures.",
            "Responsible security tooling enforces explicit target-host authorization guards (refusing to scan public third-party domains unless explicitly whitelisted), bounded crawl depth, and clear remediation guidance (parameterized queries and context-aware output encoding)."
        ],
        "objectives": [
            "Discover HTML <form> inputs and URL query parameters safely using BeautifulSoup4 and urllib.parse.",
            "Detect reflected XSS safely using benign unique alphanumeric canary markers wrapped in harmless probe delimiters rather than destructive payloads.",
            "Detect potential error-based SQL injection using regex signatures across MySQL, PostgreSQL, SQLite, and MSSQL error leaks.",
            "Enforce a strict localhost/staging allowlist guard and produce structured vulnerability reports with remediation fixes."
        ],
        "existing_issues": [
            "Naive scanners fire destructive payloads without checking if an endpoint is authorized for testing.",
            "Searching only for exact '<script>alert(1)</script>' misses attribute-context reflections and flags pages that safely HTML-encoded '&lt;script&gt;'.",
            "Skipping form hidden fields (like CSRF tokens or default parameters) causes target forms to reject requests before reaching SQL/template logic."
        ],
        "proposed_advantages": [
            "Strict host allowlist prevents accidental scanning outside authorized test/lab targets.",
            "Checks raw unescaped canary reflection specifically—ignoring properly HTML-escaped '&lt;' output to reduce false positives.",
            "Preserves hidden form fields and uses persistent requests.Session() cookies across multi-step scans."
        ],
        "setup_steps": [
            "Install dependencies: pip install requests beautifulsoup4",
            "Start a local vulnerable practice app (e.g., OWASP Juice Shop or local Flask test lab on http://127.0.0.1:5000)",
            "Run python scanner.py --url http://127.0.0.1:5000/search --allow-host 127.0.0.1"
        ],
        "tradeoffs": [
            "Error-based SQLi detection catches verbose database error leaks; blind/time-based SQLi requires differential boolean or response-latency checks.",
            "Static HTML form parsing via BeautifulSoup does not execute React/Vue client-side JavaScript routes—headless browser crawling (Playwright) is needed for SPAs."
        ],
        "system_requirements": {
            "hardware": "Any PC/Laptop with 2 GB+ RAM",
            "software": "Python 3.10+, requests, beautifulsoup4"
        },
        "codeFiles": [
            {
                "filename": "scanner.py",
                "language": "python",
                "code": '''import argparse
import re
from urllib.parse import urljoin, urlparse
import requests
from bs4 import BeautifulSoup

SQL_ERROR_PATTERNS = [
    r"you have an error in your sql syntax",
    r"warning:\\s*mysql",
    r"unclosed quotation mark after the character string",
    r"sqlite3\\.OperationalError",
    r"pg_query\\(\\): Query failed",
    r"ORA-01756",
]

XSS_CANARY = "FORGE_XSS_PROBE_9182"
XSS_PROBES = [f"<svg/{XSS_CANARY}>", f"\\"{XSS_CANARY}=1"]
SQLI_PROBES = ["'", "' OR '1'='1", "\\")"]


def verify_authorized_scope(url: str, allowed_hosts: set[str]) -> None:
    host = (urlparse(url).hostname or "").lower()
    if host not in allowed_hosts:
        raise SystemExit(f"Scope guard blocked '{host}'. Authorize explicitly via --allow-host.")


def scan_forms(session: requests.Session, base_url: str) -> list[dict]:
    findings = []
    resp = session.get(base_url, timeout=8)
    soup = BeautifulSoup(resp.text, "html.parser")

    for idx, form in enumerate(soup.find_all("form"), 1):
        action = urljoin(base_url, form.get("action") or "")
        method = (form.get("method") or "get").lower()
        inputs = form.find_all(["input", "textarea"])
        base_data = {inp.get("name"): inp.get("value", "test") for inp in inputs if inp.get("name")}
        if not base_data:
            continue

        for target_field in list(base_data.keys()):
            for probe in XSS_PROBES:
                data = dict(base_data, **{target_field: probe})
                r = session.post(action, data=data, timeout=8) if method == "post" else session.get(action, params=data, timeout=8)
                if probe in r.text:
                    findings.append({"type": "Reflected XSS", "form": idx, "field": target_field, "url": action})
                    break

            for probe in SQLI_PROBES:
                data = dict(base_data, **{target_field: probe})
                r = session.post(action, data=data, timeout=8) if method == "post" else session.get(action, params=data, timeout=8)
                if any(re.search(pat, r.text, re.I) for pat in SQL_ERROR_PATTERNS):
                    findings.append({"type": "Error-Based SQLi", "form": idx, "field": target_field, "url": action})
                    break
    return findings


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Authorized Lab SQLi & XSS Scanner")
    p.add_argument("--url", required=True)
    p.add_argument("--allow-host", action="append", default=["127.0.0.1", "localhost"])
    args = p.parse_args()

    verify_authorized_scope(args.url, {h.lower() for h in args.allow_host})
    with requests.Session() as sess:
        results = scan_forms(sess, args.url)
        print(f"Scan complete: {len(results)} potential issue(s) found.")
        for item in results:
            print(" -", item)
'''
            },
            {"filename": "requirements.txt", "language": "text", "code": "requests>=2.31.0\nbeautifulsoup4>=4.12.0\n"},
            {"filename": "README.md", "language": "markdown", "code": "# Authorized SQLi & XSS Scanner\nEnforces explicit host allowlist before probing HTML forms for unescaped reflections and SQL errors."}
        ],
        "vivaQuestions": [
            {
                "question": "Why does the scanner check for the raw unescaped probe string in r.text rather than just the canary word?",
                "answer": "If a server properly HTML-escapes '<' into '&lt;', the canary text still appears in the page safely. Checking whether the literal unescaped probe delimiter ('<svg/...') survived proves missing output encoding."
            },
            {
                "question": "What is the definitive fix for SQL injection vs. Reflected XSS?",
                "answer": "SQL injection is fixed by parameterized queries (PreparedStatements / bound parameters) that separate SQL code from data. Reflected XSS is fixed by context-aware output encoding (HTML entity encoding, CSP headers, and avoiding innerHTML)."
            },
            {
                "question": "Why include an explicit host scope guard in a student vulnerability scanner?",
                "answer": "Running automated probes against unowned external websites without written authorization violates computer misuse laws and ethics policies. A strict allowlist confines scans to localhost/staging lab targets."
            }
        ],
        "slides": [
            ("Automated SQLi & XSS Vulnerability Tester", "Authorized form crawling, safe canary probes, and remediation"),
            ("Web AppSec Motivation", "Catching OWASP Top-10 injection flaws during staging CI checks"),
            ("Scope & Ethical Authorization", "Enforcing explicit target allowlists before transmitting probes"),
            ("Form Discovery Pipeline", "Extracting actions, HTTP methods, and hidden fields with BeautifulSoup4"),
            ("Reflected XSS Probing", "Distinguishing dangerous raw HTML reflection from safe entity encoding"),
            ("Error-Based SQLi Signatures", "Matching verbose MySQL, PostgreSQL, SQLite, and Oracle leaks"),
            ("Limitations of Static Crawlers", "Blind SQLi latency checks and SPA headless-browser rendering"),
            ("Remediation Engineering", "Parameterized queries, context encoding, and Content-Security-Policy"),
            ("Lab Verification Demo", "Scanning a local intentionally vulnerable Flask app safely"),
            ("Future Scope", "SARIF CI/CD reporting and Playwright DOM-XSS instrumentation")
        ]
    },

    "cybersecurity-27": {
        "overview_paragraphs": [
            "Signature-based Intrusion Detection Systems (like traditional Snort rules) catch known attacks reliably but remain blind to novel zero-day traffic patterns. This Deep Learning Network Intrusion Detection System (NIDS) pairs a Scapy packet-flow feature extractor with a PyTorch Autoencoder trained strictly on normal baseline network flows: at inference time, anomalous port scans, DDoS floods, or data exfiltration spikes produce high reconstruction Mean Squared Error (MSE) above a calibrated percentile threshold.",
            "Training an unsupervised autoencoder on benign traffic (or CICIDS2017/NSL-KDD benchmark features) eliminates the requirement to have labeled examples of every future exploit."
        ],
        "objectives": [
            "Extract numeric flow-level telemetry (packet count, byte rate, mean packet length, SYN/ACK ratio, duration) from live interfaces or PCAP files with Scapy.",
            "Normalize flow vectors using a StandardScaler fit strictly on benign baseline traffic.",
            "Train a symmetric PyTorch Autoencoder with Bottleneck compression and set the anomaly threshold at the 99th percentile of benign validation reconstruction MSE.",
            "Stream flagged anomalous flow alerts to a FastAPI /alerts endpoint for SOC visualization."
        ],
        "existing_issues": [
            "Supervised binary classifiers trained only on known 2017 attack signatures fail to generalize to unseen attack vectors.",
            "Fitting StandardScaler on mixed train+test traffic leaks test statistics and skews threshold calibration.",
            "Inspecting individual packets in isolation misses slow-and-low port scans or volumetric flow bursts."
        ],
        "proposed_advantages": [
            "Unsupervised anomaly detection flags zero-day traffic deviations without needing attack labels.",
            "Flow-level aggregation compresses millions of packets into compact feature vectors with sub-millisecond PyTorch scoring.",
            "Percentile-based threshold calibration controls false-positive alert fatigue explicitly."
        ],
        "setup_steps": [
            "Install dependencies: pip install torch scapy scikit-learn numpy fastapi uvicorn",
            "Train baseline autoencoder on benign flow vectors: python nids_model.py",
            "Score PCAP flows or start the alert API service"
        ],
        "tradeoffs": [
            "Autoencoder anomaly detection catches novel deviations well, but major legitimate network changes (like a new backup service) require baseline retraining to avoid false alerts.",
            "Production 10 Gbps+ NIDS deployments pair Python/PyTorch inference with C/eBPF or Zeek/Suricata flow exporters rather than sniffing raw wire-speed packets directly in Python Scapy."
        ],
        "system_requirements": {
            "hardware": "8 GB+ RAM; CPU sufficient for tabular flow autoencoders, GPU optional",
            "software": "Python 3.10+, PyTorch 2.2+, Scapy, scikit-learn, FastAPI"
        },
        "codeFiles": [
            {
                "filename": "nids_model.py",
                "language": "python",
                "code": '''import numpy as np
import torch
import torch.nn as nn
from sklearn.preprocessing import StandardScaler


class FlowAutoencoder(nn.Module):
    """Symmetric bottleneck autoencoder trained exclusively on benign network flows."""

    def __init__(self, input_dim: int = 8):
        super().__init__()
        self.encoder = nn.Sequential(
            nn.Linear(input_dim, 16),
            nn.ReLU(),
            nn.Linear(16, 4),
            nn.ReLU(),
        )
        self.decoder = nn.Sequential(
            nn.Linear(4, 16),
            nn.ReLU(),
            nn.Linear(16, input_dim),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.decoder(self.encoder(x))


def train_and_calibrate(benign_flows: np.ndarray, epochs: int = 40):
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(benign_flows).astype(np.float32)
    tensor_x = torch.from_numpy(X_scaled)

    model = FlowAutoencoder(input_dim=X_scaled.shape[1])
    opt = torch.optim.Adam(model.parameters(), lr=1e-3)
    loss_fn = nn.MSELoss()

    model.train()
    for _ in range(epochs):
        opt.zero_grad()
        recon = model(tensor_x)
        loss = loss_fn(recon, tensor_x)
        loss.backward()
        opt.step()

    model.eval()
    with torch.no_grad():
        per_sample_mse = ((model(tensor_x) - tensor_x) ** 2).mean(dim=1).numpy()
    threshold = float(np.percentile(per_sample_mse, 99.0))
    return model, scaler, threshold


if __name__ == "__main__":
    rng = np.random.default_rng(42)
    # 8 flow features: [duration, pkt_count, byte_count, mean_pkt, syn_ratio, ack_ratio, dst_port_ent, rate]
    benign = rng.normal(loc=[2.0, 24.0, 18000.0, 750.0, 0.1, 0.8, 0.2, 9000.0],
                        scale=[0.5, 5.0, 3500.0, 100.0, 0.03, 0.08, 0.05, 1800.0], size=(800, 8))
    model, scaler, thresh = train_and_calibrate(benign)
    print(f"Calibrated 99th-percentile MSE anomaly threshold: {thresh:.4f}")

    # Test an anomalous SYN-flood / scan flow
    attack = np.array([[0.1, 950.0, 57000.0, 60.0, 0.98, 0.01, 0.95, 570000.0]])
    attack_t = torch.from_numpy(scaler.transform(attack).astype(np.float32))
    with torch.no_grad():
        score = float(((model(attack_t) - attack_t) ** 2).mean().item())
    print(f"Attack flow MSE={score:.4f} | Anomaly={score > thresh}")
'''
            },
            {"filename": "requirements.txt", "language": "text", "code": "torch>=2.2.0\nscapy>=2.5.0\nscikit-learn>=1.4.0\nnumpy>=1.26.0\n"},
            {"filename": "README.md", "language": "markdown", "code": "# Deep Learning NIDS (PyTorch Autoencoder)\nUnsupervised network flow anomaly detection calibrated via 99th-percentile reconstruction MSE."}
        ],
        "vivaQuestions": [
            {
                "question": "Why train the NIDS autoencoder strictly on benign traffic rather than mixed normal+attack flows?",
                "answer": "An autoencoder learns to reconstruct whatever distribution it sees during training. Training exclusively on normal traffic ensures the bottleneck compresses benign correlations tightly, causing unfamiliar attacks to incur large reconstruction errors."
            },
            {
                "question": "How is the anomaly threshold selected in practice to balance security and alert fatigue?",
                "answer": "After training, we compute reconstruction MSE over a held-out benign validation set and pick a high quantile (e.g., 99th percentile) or tune against labeled attack recall/FPR curves so false alarms remain manageable."
            },
            {
                "question": "Why extract flow-level statistics instead of passing raw Ethernet payload bytes into a dense network?",
                "answer": "Most modern traffic is TLS-encrypted, making payload bytes high-entropy noise. Flow features (packet rates, inter-arrival timing, TCP flag ratios, byte counts) remain informative even on encrypted traffic and protect payload privacy."
            }
        ],
        "slides": [
            ("Network Intrusion Detection with Deep Learning", "Unsupervised flow anomaly detection via PyTorch Autoencoders"),
            ("Limitations of Signature NIDS", "Why static rules miss zero-day exploits and encrypted anomalies"),
            ("Flow-Based Telemetry Extraction", "Aggregating packets into duration, byte rate, and TCP flag ratios"),
            ("Unsupervised Autoencoder Design", "Symmetric 8 -> 16 -> 4 -> 16 -> 8 bottleneck compression"),
            ("Scaling & Leakage Hygiene", "Fitting StandardScaler strictly on benign baseline flows"),
            ("Threshold Calibration", "Setting anomaly cutoffs via 99th-percentile validation MSE"),
            ("FastAPI + SOC Alert Pipeline", "Streaming high-MSE flows for real-time analyst triage"),
            ("Synthetic & Benchmark Results", "Evaluating detection rate vs false-positive rate on flood/scan flows"),
            ("Live Scoring Demonstration", "Comparing benign traffic MSE against SYN-flood reconstruction error"),
            ("Future Scope", "Zeek/eBPF high-speed flow export and LSTM sequence autoencoders")
        ]
    }
}
