import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';

const _saffron = Color(0xFFFF8F00);
const _navy = Color(0xFF10091F);
const _card = Color(0xFF211637);
const _gold = Color(0xFFFFD54F);
const _muted = Color(0xFFB7AEC7);

void main() {
  runApp(const JyotishAiApp());
}

class JyotishAiApp extends StatefulWidget {
  const JyotishAiApp({super.key});

  @override
  State<JyotishAiApp> createState() => _JyotishAiAppState();
}

class _JyotishAiAppState extends State<JyotishAiApp> {
  final _api = JyotishApi();
  bool _ready = false;
  String? _startupError;
  int _tabIndex = 0;
  Map<String, dynamic>? _kundli;
  Map<String, dynamic>? _numerology;
  int _chatCount = 0;
  int _freeLimit = -1;
  bool _isPremium = false;

  @override
  void initState() {
    super.initState();
    _initialize();
  }

  Future<void> _initialize() async {
    try {
      await _api.initialize();
      final status = await _api.ensureGuestSession();
      if (!mounted) return;
      setState(() {
        _chatCount = status['chat_count'] as int? ?? 0;
        _freeLimit = status['free_limit'] as int? ?? -1;
        _isPremium = status['is_premium'] as bool? ?? false;
        _ready = true;
      });
    } catch (error) {
      if (!mounted) return;
      setState(() {
        _startupError = error.toString();
        _ready = true;
      });
    }
  }

  Future<void> _showSettings() async {
    final controller = TextEditingController(text: _api.baseUrl);
    final saved = await showDialog<String>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Backend address'),
        content: TextField(
          controller: controller,
          keyboardType: TextInputType.url,
          decoration: const InputDecoration(
            labelText: 'JyotishAI API URL',
            hintText: 'http://10.0.2.2:8000',
            helperText:
                'Android emulator: 10.0.2.2. Phone: your computer’s LAN IP.',
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: const Text('Cancel'),
          ),
          FilledButton(
            onPressed: () => Navigator.pop(context, controller.text.trim()),
            child: const Text('Save'),
          ),
        ],
      ),
    );
    controller.dispose();

    if (saved == null || !mounted) return;
    try {
      await _api.setBaseUrl(saved);
      setState(() {
        _ready = false;
        _startupError = null;
      });
      await _initialize();
    } catch (error) {
      _notify(error.toString());
    }
  }

  void _notify(String message) {
    if (!mounted) return;
    ScaffoldMessenger.of(context)
      ..hideCurrentSnackBar()
      ..showSnackBar(SnackBar(content: Text(message)));
  }

  Future<void> _onKundliGenerated(Map<String, dynamic> report) async {
    setState(() => _kundli = report);
    await _api.saveContext('jyotish_kundli', report);
    _notify('Kundli generated and ready to use in chat.');
  }

  Future<void> _onNumerologyGenerated(Map<String, dynamic> report) async {
    setState(() => _numerology = report);
    await _api.saveContext('jyotish_numerology', report);
    _notify('Numerology report generated.');
  }

  void _onChatCountChanged(int count) {
    setState(() => _chatCount = count);
  }

  @override
  Widget build(BuildContext context) {
    final pages = <Widget>[
      HomePage(
        api: _api,
        onOpenTab: (index) => setState(() => _tabIndex = index),
      ),
      KundliPage(api: _api, onGenerated: _onKundliGenerated),
      NumerologyPage(api: _api, onGenerated: _onNumerologyGenerated),
      ChatPage(
        api: _api,
        kundli: _kundli,
        numerology: _numerology,
        chatCount: _chatCount,
        freeLimit: _freeLimit,
        isPremium: _isPremium,
        onChatCountChanged: _onChatCountChanged,
      ),
    ];

    return MaterialApp(
      title: 'JyotishAI',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        brightness: Brightness.dark,
        scaffoldBackgroundColor: _navy,
        colorScheme: ColorScheme.fromSeed(
          seedColor: _saffron,
          brightness: Brightness.dark,
          surface: _card,
        ),
        appBarTheme: const AppBarTheme(
          backgroundColor: _navy,
          foregroundColor: _gold,
          centerTitle: false,
          elevation: 0,
          scrolledUnderElevation: 0,
          iconTheme: IconThemeData(color: _gold),
        ),
        cardTheme: CardThemeData(
          color: _card,
          elevation: 0,
          margin: EdgeInsets.zero,
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(18),
            side: const BorderSide(color: Colors.white10),
          ),
        ),
        inputDecorationTheme: InputDecorationTheme(
          filled: true,
          fillColor: const Color(0xFF191128),
          contentPadding:
              const EdgeInsets.symmetric(horizontal: 16, vertical: 15),
          border: OutlineInputBorder(
            borderRadius: BorderRadius.circular(14),
            borderSide: const BorderSide(color: Colors.white12),
          ),
          enabledBorder: OutlineInputBorder(
            borderRadius: BorderRadius.circular(14),
            borderSide: const BorderSide(color: Colors.white12),
          ),
          focusedBorder: OutlineInputBorder(
            borderRadius: BorderRadius.circular(14),
            borderSide: const BorderSide(color: _saffron, width: 1.5),
          ),
          labelStyle: const TextStyle(color: _muted),
          hintStyle: const TextStyle(color: Colors.white38),
        ),
        filledButtonTheme: FilledButtonThemeData(
          style: FilledButton.styleFrom(
            minimumSize: const Size.fromHeight(52),
            shape: RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(14),
            ),
          ),
        ),
        navigationBarTheme: NavigationBarThemeData(
          backgroundColor: _navy,
          indicatorColor: _saffron.withValues(alpha: 0.18),
          labelTextStyle: WidgetStateProperty.resolveWith(
            (states) => TextStyle(
              color: states.contains(WidgetState.selected) ? _gold : _muted,
              fontSize: 12,
              fontWeight: states.contains(WidgetState.selected)
                  ? FontWeight.w600
                  : FontWeight.normal,
            ),
          ),
        ),
        snackBarTheme: SnackBarThemeData(
          behavior: SnackBarBehavior.floating,
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(14),
          ),
        ),
        useMaterial3: true,
      ),
      home: Scaffold(
        appBar: AppBar(
          title: const Row(
            children: [
              Icon(Icons.auto_awesome, size: 22),
              SizedBox(width: 10),
              Text(
                'JyotishAI',
                style: TextStyle(fontWeight: FontWeight.w700),
              ),
            ],
          ),
          actions: [
            IconButton(
              tooltip: 'Backend settings',
              onPressed: _showSettings,
              icon: const Icon(Icons.settings_outlined),
            ),
          ],
        ),
        body: !_ready
            ? const Center(child: CircularProgressIndicator())
            : _startupError != null
                ? _StartupError(
                    message: _startupError!,
                    onRetry: () {
                      setState(() {
                        _ready = false;
                        _startupError = null;
                      });
                      _initialize();
                    },
                    onSettings: _showSettings,
                  )
                : IndexedStack(index: _tabIndex, children: pages),
        bottomNavigationBar: NavigationBar(
          selectedIndex: _tabIndex,
          onDestinationSelected: (index) => setState(() => _tabIndex = index),
          destinations: const [
            NavigationDestination(
              icon: Icon(Icons.wb_sunny_outlined),
              label: 'Panchang',
            ),
            NavigationDestination(
              icon: Icon(Icons.auto_awesome_outlined),
              label: 'Kundli',
            ),
            NavigationDestination(
              icon: Icon(Icons.looks_two_outlined),
              label: 'Numbers',
            ),
            NavigationDestination(
              icon: Icon(Icons.chat_bubble_outline),
              label: 'Chat',
            ),
          ],
        ),
      ),
    );
  }
}

class JyotishApi {
  static const _defaultUrl = 'http://10.0.2.2:8000';
  late SharedPreferences _preferences;
  String baseUrl = _defaultUrl;
  String? _token;

  String get _root => baseUrl.replaceFirst(RegExp(r'/+$'), '');

  Future<void> initialize() async {
    _preferences = await SharedPreferences.getInstance();
    baseUrl = _preferences.getString('api_base_url') ?? _defaultUrl;
    _token = _preferences.getString('auth_token');
    final savedKundli = _preferences.getString('jyotish_kundli');
    final savedNumerology = _preferences.getString('jyotish_numerology');
    if (savedKundli != null) {
      cachedKundli = Map<String, dynamic>.from(jsonDecode(savedKundli) as Map);
    }
    if (savedNumerology != null) {
      cachedNumerology =
          Map<String, dynamic>.from(jsonDecode(savedNumerology) as Map);
    }
  }

  Map<String, dynamic>? cachedKundli;
  Map<String, dynamic>? cachedNumerology;

  Future<void> setBaseUrl(String value) async {
    final uri = Uri.tryParse(value);
    if (uri == null ||
        !uri.hasScheme ||
        !uri.hasAuthority ||
        !{'http', 'https'}.contains(uri.scheme)) {
      throw const ApiException(
          'Enter a valid http:// or https:// API address.');
    }
    baseUrl = value.replaceFirst(RegExp(r'/+$'), '');
    _token = null;
    await _preferences.setString('api_base_url', baseUrl);
    await _preferences.remove('auth_token');
  }

  Future<Map<String, dynamic>> ensureGuestSession() async {
    if (_token == null) {
      final response = await _request('POST', '/api/v1/auth/guest');
      _token = response['token'] as String?;
      if (_token == null) {
        throw const ApiException('Server returned no login token.');
      }
      await _preferences.setString('auth_token', _token!);
      return response;
    }
    try {
      return await getStatus();
    } on ApiException catch (error) {
      if (error.statusCode != 401) rethrow;
      _token = null;
      await _preferences.remove('auth_token');
      return ensureGuestSession();
    }
  }

  Future<Map<String, dynamic>> getStatus() =>
      _request('GET', '/api/v1/auth/status');

  Future<Map<String, dynamic>> getPanchang() =>
      _request('GET', '/api/v1/astrology/daily-panchang');

  Future<Map<String, dynamic>> createKundli({
    required String name,
    required String birthDate,
    required String birthTime,
    required String birthPlace,
    required double latitude,
    required double longitude,
    required double timezoneOffset,
  }) =>
      _request(
        'POST',
        '/api/v1/astrology/kundli',
        body: {
          'name': name,
          'birth_date': birthDate,
          'birth_time': birthTime,
          'birth_place': birthPlace,
          'lat': latitude,
          'lon': longitude,
          'tz_offset': timezoneOffset,
        },
      );

  Future<Map<String, dynamic>> createNumerology({
    required String name,
    required String birthDate,
  }) =>
      _request(
        'POST',
        '/api/v1/numerology/report',
        body: {'name': name, 'birth_date': birthDate},
      );

  Future<Map<String, dynamic>> sendMessage({
    required String message,
    Map<String, dynamic>? kundli,
    Map<String, dynamic>? numerology,
  }) =>
      _request(
        'POST',
        '/api/v1/chat/send',
        body: {
          'message': message,
          'language': 'en',
          'kundli_data': kundli,
          'numerology_data': numerology,
        },
      );

  Future<void> saveContext(String key, Map<String, dynamic> value) async {
    if (key == 'jyotish_kundli') cachedKundli = value;
    if (key == 'jyotish_numerology') cachedNumerology = value;
    await _preferences.setString(key, jsonEncode(value));
  }

  Future<Map<String, dynamic>> _request(
    String method,
    String path, {
    Map<String, dynamic>? body,
  }) async {
    final uri = Uri.parse('$_root$path');
    final headers = <String, String>{'Accept': 'application/json'};
    if (body != null) headers['Content-Type'] = 'application/json';
    if (_token != null) headers['Authorization'] = 'Bearer $_token';

    late http.Response response;
    try {
      if (method == 'POST') {
        response = await http
            .post(uri, headers: headers, body: jsonEncode(body ?? const {}))
            .timeout(const Duration(seconds: 45));
      } else {
        response = await http
            .get(uri, headers: headers)
            .timeout(const Duration(seconds: 15));
      }
    } on Exception catch (error) {
      throw ApiException(
        'Could not reach $_root. Check the backend address and that the server is running. ($error)',
      );
    }

    dynamic decoded;
    try {
      decoded = jsonDecode(response.body);
    } on FormatException {
      throw ApiException(
        'The server returned an invalid response (${response.statusCode}).',
        statusCode: response.statusCode,
      );
    }
    if (response.statusCode < 200 || response.statusCode >= 300) {
      final detail = decoded is Map ? decoded['detail'] : null;
      throw ApiException(
        detail?.toString() ?? 'Request failed (${response.statusCode}).',
        statusCode: response.statusCode,
      );
    }
    if (decoded is! Map<String, dynamic>) {
      throw const ApiException('The server response was not a JSON object.');
    }
    return decoded;
  }
}

class ApiException implements Exception {
  const ApiException(this.message, {this.statusCode});

  final String message;
  final int? statusCode;

  @override
  String toString() => message;
}

class _StartupError extends StatelessWidget {
  const _StartupError({
    required this.message,
    required this.onRetry,
    required this.onSettings,
  });

  final String message;
  final VoidCallback onRetry;
  final VoidCallback onSettings;

  @override
  Widget build(BuildContext context) => Center(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              const Icon(Icons.cloud_off_outlined, size: 52, color: _gold),
              const SizedBox(height: 16),
              const Text(
                'Can’t connect to JyotishAI',
                style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold),
              ),
              const SizedBox(height: 8),
              Text(message, textAlign: TextAlign.center),
              const SizedBox(height: 20),
              FilledButton(onPressed: onRetry, child: const Text('Retry')),
              TextButton(
                onPressed: onSettings,
                child: const Text('Change backend address'),
              ),
            ],
          ),
        ),
      );
}

class HomePage extends StatefulWidget {
  const HomePage({required this.api, required this.onOpenTab, super.key});

  final JyotishApi api;
  final ValueChanged<int> onOpenTab;

  @override
  State<HomePage> createState() => _HomePageState();
}

class _HomePageState extends State<HomePage> {
  Map<String, dynamic>? _panchang;
  String? _error;
  bool _loading = true;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      final data = await widget.api.getPanchang();
      if (mounted) setState(() => _panchang = data);
    } catch (error) {
      if (mounted) setState(() => _error = error.toString());
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) => RefreshIndicator(
        onRefresh: _load,
        child: ListView(
          padding: const EdgeInsets.all(16),
          children: [
            const _HeroCard(),
            const SizedBox(height: 24),
            Row(
              children: [
                const Expanded(
                  child: Text(
                    'Today at a glance',
                    style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold),
                  ),
                ),
                IconButton(
                  tooltip: 'Refresh Panchang',
                  onPressed: _load,
                  icon: const Icon(Icons.refresh),
                ),
              ],
            ),
            if (_loading)
              const Padding(
                padding: EdgeInsets.all(36),
                child: Center(child: CircularProgressIndicator()),
              )
            else if (_error != null)
              _ErrorCard(message: _error!, onRetry: _load)
            else if (_panchang != null)
              _PanchangGrid(data: _panchang!),
            const SizedBox(height: 24),
            const Text(
              'Explore JyotishAI',
              style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 12),
            _ExploreTile(
              icon: Icons.auto_awesome,
              title: 'Generate your Kundli',
              subtitle: 'Birth chart, planets, and Vimshottari Dasha',
              onTap: () => widget.onOpenTab(1),
            ),
            _ExploreTile(
              icon: Icons.looks_two,
              title: 'Numerology report',
              subtitle: 'Life path, destiny, lucky colors, and more',
              onTap: () => widget.onOpenTab(2),
            ),
            _ExploreTile(
              icon: Icons.chat,
              title: 'Ask JyotishAI',
              subtitle: 'Chat in English with your chart context',
              onTap: () => widget.onOpenTab(3),
            ),
          ],
        ),
      );
}

class _HeroCard extends StatelessWidget {
  const _HeroCard();

  @override
  Widget build(BuildContext context) => Container(
        width: double.infinity,
        padding: const EdgeInsets.all(22),
        decoration: BoxDecoration(
          borderRadius: BorderRadius.circular(22),
          border: Border.all(color: _gold.withValues(alpha: 0.18)),
          gradient: const LinearGradient(
            begin: Alignment.topLeft,
            end: Alignment.bottomRight,
            colors: [Color(0xFF42265D), Color(0xFF211637), Color(0xFF191128)],
          ),
        ),
        child: const Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Icon(Icons.wb_twilight, color: _gold, size: 18),
                SizedBox(width: 8),
                Text(
                  'YOUR DAILY COSMIC GUIDE',
                  style: TextStyle(
                    color: _gold,
                    fontSize: 11,
                    fontWeight: FontWeight.w700,
                    letterSpacing: 1.2,
                  ),
                ),
              ],
            ),
            SizedBox(height: 16),
            Text(
              'Find your cosmic rhythm',
              style: TextStyle(fontSize: 25, fontWeight: FontWeight.bold),
            ),
            SizedBox(height: 8),
            Text(
              'Explore your daily Panchang, birth chart, and personal numbers.',
              style: TextStyle(color: _muted, height: 1.4),
            ),
          ],
        ),
      );
}

class _PageIntro extends StatelessWidget {
  const _PageIntro({
    required this.icon,
    required this.title,
    required this.subtitle,
  });

  final IconData icon;
  final String title;
  final String subtitle;

  @override
  Widget build(BuildContext context) => Padding(
        padding: const EdgeInsets.only(bottom: 18),
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            CircleAvatar(
              radius: 25,
              backgroundColor: _saffron.withValues(alpha: 0.12),
              foregroundColor: _gold,
              child: Icon(icon),
            ),
            const SizedBox(width: 14),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    title,
                    style: const TextStyle(
                      fontSize: 23,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                  const SizedBox(height: 5),
                  Text(subtitle, style: const TextStyle(color: _muted)),
                ],
              ),
            ),
          ],
        ),
      );
}

class _PanchangGrid extends StatelessWidget {
  const _PanchangGrid({required this.data});

  final Map<String, dynamic> data;

  @override
  Widget build(BuildContext context) {
    final tithi = data['tithi'] as Map? ?? {};
    final nakshatra = data['nakshatra'] as Map? ?? {};
    final moonHindi = data['moon_rashi_hi']?.toString() ?? '';
    final items = <(String, String)>[
      ('Vara', data['vara']?.toString() ?? '—'),
      (
        'Tithi',
        '${tithi['paksha'] ?? ''} ${tithi['name'] ?? '—'}'.trim(),
      ),
      ('Nakshatra', nakshatra['name']?.toString() ?? '—'),
      ('Yoga', data['yoga']?.toString() ?? '—'),
      ('Karana', data['karana']?.toString() ?? '—'),
      ('Sun Rashi', data['sun_rashi']?.toString() ?? '—'),
      (
        'Moon Rashi',
        '${data['moon_rashi'] ?? '—'}${moonHindi.isNotEmpty ? ' · $moonHindi' : ''}',
      ),
    ];
    return LayoutBuilder(
      builder: (context, constraints) {
        final columns = constraints.maxWidth >= 900
            ? 4
            : constraints.maxWidth >= 560
                ? 3
                : 2;
        return GridView.builder(
          shrinkWrap: true,
          physics: const NeverScrollableScrollPhysics(),
          itemCount: items.length,
          gridDelegate: SliverGridDelegateWithFixedCrossAxisCount(
            crossAxisCount: columns,
            mainAxisSpacing: 10,
            crossAxisSpacing: 10,
            childAspectRatio: columns == 2 ? 1.65 : 1.45,
          ),
          itemBuilder: (context, index) => Card(
            child: Padding(
              padding: const EdgeInsets.all(14),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  Text(
                    items[index].$1.toUpperCase(),
                    style: const TextStyle(
                      color: _muted,
                      fontSize: 10,
                      fontWeight: FontWeight.w600,
                      letterSpacing: 1,
                    ),
                  ),
                  const SizedBox(height: 8),
                  Text(
                    items[index].$2,
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                    style: const TextStyle(
                      color: _gold,
                      fontWeight: FontWeight.w600,
                      height: 1.25,
                    ),
                  ),
                ],
              ),
            ),
          ),
        );
      },
    );
  }
}

class _ExploreTile extends StatelessWidget {
  const _ExploreTile({
    required this.icon,
    required this.title,
    required this.subtitle,
    required this.onTap,
  });

  final IconData icon;
  final String title;
  final String subtitle;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) => Card(
        child: ListTile(
          contentPadding:
              const EdgeInsets.symmetric(horizontal: 16, vertical: 7),
          onTap: onTap,
          leading: CircleAvatar(
            backgroundColor: _saffron.withValues(alpha: 0.12),
            foregroundColor: _gold,
            child: Icon(icon),
          ),
          title:
              Text(title, style: const TextStyle(fontWeight: FontWeight.w600)),
          subtitle: Padding(
            padding: const EdgeInsets.only(top: 3),
            child: Text(subtitle, style: const TextStyle(color: _muted)),
          ),
          trailing: const Icon(Icons.arrow_forward_ios, size: 15),
        ),
      );
}

class KundliPage extends StatefulWidget {
  const KundliPage({required this.api, required this.onGenerated, super.key});

  final JyotishApi api;
  final ValueChanged<Map<String, dynamic>> onGenerated;

  @override
  State<KundliPage> createState() => _KundliPageState();
}

class _KundliPageState extends State<KundliPage> {
  final _formKey = GlobalKey<FormState>();
  final _name = TextEditingController();
  final _place = TextEditingController(text: 'Delhi');
  final _latitude = TextEditingController(text: '28.6139');
  final _longitude = TextEditingController(text: '77.2090');
  final _timezone = TextEditingController(text: '5.5');
  DateTime? _birthDate;
  TimeOfDay _birthTime = const TimeOfDay(hour: 12, minute: 0);
  Map<String, dynamic>? _report;
  bool _loading = false;

  @override
  void dispose() {
    _name.dispose();
    _place.dispose();
    _latitude.dispose();
    _longitude.dispose();
    _timezone.dispose();
    super.dispose();
  }

  Future<void> _pickDate() async {
    final value = await showDatePicker(
      context: context,
      initialDate: DateTime(2000),
      firstDate: DateTime(1900),
      lastDate: DateTime.now(),
    );
    if (value != null) setState(() => _birthDate = value);
  }

  Future<void> _pickTime() async {
    final value =
        await showTimePicker(context: context, initialTime: _birthTime);
    if (value != null) setState(() => _birthTime = value);
  }

  Future<void> _generate() async {
    if (!_formKey.currentState!.validate()) return;
    if (_birthDate == null) {
      _showMessage('Select your birth date.');
      return;
    }
    setState(() => _loading = true);
    try {
      final result = await widget.api.createKundli(
        name: _name.text.trim(),
        birthDate:
            '${_birthDate!.year.toString().padLeft(4, '0')}-${_birthDate!.month.toString().padLeft(2, '0')}-${_birthDate!.day.toString().padLeft(2, '0')}',
        birthTime:
            '${_birthTime.hour.toString().padLeft(2, '0')}:${_birthTime.minute.toString().padLeft(2, '0')}',
        birthPlace: _place.text.trim(),
        latitude: double.parse(_latitude.text),
        longitude: double.parse(_longitude.text),
        timezoneOffset: double.parse(_timezone.text),
      );
      if (!mounted) return;
      setState(() => _report = result);
      widget.onGenerated(result);
    } catch (error) {
      _showMessage(error.toString());
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  void _showMessage(String message) {
    ScaffoldMessenger.of(context)
        .showSnackBar(SnackBar(content: Text(message)));
  }

  @override
  Widget build(BuildContext context) => ListView(
        padding: const EdgeInsets.all(16),
        children: [
          const _PageIntro(
            icon: Icons.auto_awesome,
            title: 'Vedic Kundli',
            subtitle: 'Enter birth details to calculate your chart.',
          ),
          Form(
            key: _formKey,
            child: Card(
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: Column(
                  children: [
                    TextFormField(
                      controller: _name,
                      textCapitalization: TextCapitalization.words,
                      decoration: const InputDecoration(labelText: 'Full name'),
                      validator: (value) =>
                          value == null || value.trim().isEmpty
                              ? 'Enter your name'
                              : null,
                    ),
                    const SizedBox(height: 10),
                    _PickerTile(
                      title: 'Birth date',
                      value: _birthDate == null
                          ? 'Select date'
                          : '${_birthDate!.year}-${_birthDate!.month.toString().padLeft(2, '0')}-${_birthDate!.day.toString().padLeft(2, '0')}',
                      onTap: _pickDate,
                    ),
                    _PickerTile(
                      title: 'Birth time',
                      value: _birthTime.format(context),
                      onTap: _pickTime,
                      icon: Icons.schedule_outlined,
                    ),
                    const SizedBox(height: 10),
                    TextFormField(
                      controller: _place,
                      textCapitalization: TextCapitalization.words,
                      decoration:
                          const InputDecoration(labelText: 'Birth city'),
                      validator: (value) =>
                          value == null || value.trim().isEmpty
                              ? 'Enter your birth city'
                              : null,
                    ),
                    const SizedBox(height: 10),
                    Row(
                      children: [
                        Expanded(
                          child: _numberField(
                            controller: _latitude,
                            label: 'Latitude',
                            min: -90,
                            max: 90,
                          ),
                        ),
                        const SizedBox(width: 10),
                        Expanded(
                          child: _numberField(
                            controller: _longitude,
                            label: 'Longitude',
                            min: -180,
                            max: 180,
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 10),
                    _numberField(
                      controller: _timezone,
                      label: 'Timezone offset (e.g. India 5.5)',
                      min: -12,
                      max: 14,
                    ),
                    const SizedBox(height: 14),
                    SizedBox(
                      width: double.infinity,
                      child: FilledButton.icon(
                        onPressed: _loading ? null : _generate,
                        icon: _loading
                            ? const SizedBox(
                                width: 18,
                                height: 18,
                                child:
                                    CircularProgressIndicator(strokeWidth: 2),
                              )
                            : const Icon(Icons.auto_awesome),
                        label: Text(
                          _loading ? 'Calculating…' : 'Generate my Kundli',
                        ),
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ),
          if (_report != null) ...[
            const SizedBox(height: 20),
            _KundliResult(data: _report!),
          ],
        ],
      );
}

Widget _numberField({
  required TextEditingController controller,
  required String label,
  required double min,
  required double max,
}) =>
    TextFormField(
      controller: controller,
      keyboardType:
          const TextInputType.numberWithOptions(decimal: true, signed: true),
      decoration: InputDecoration(labelText: label),
      validator: (value) {
        final number = double.tryParse(value ?? '');
        if (number == null || number < min || number > max) {
          return 'Enter $min to $max';
        }
        return null;
      },
    );

class _KundliResult extends StatelessWidget {
  const _KundliResult({required this.data});

  final Map<String, dynamic> data;

  @override
  Widget build(BuildContext context) {
    final lagna = data['lagna'] as Map? ?? {};
    final planets = data['planets'] as Map? ?? {};
    final dashas = (data['vimshottari_dasha'] as List? ?? const [])
        .whereType<Map>()
        .toList();
    final currentIndex =
        dashas.indexWhere((dasha) => dasha['is_current'] == true);
    final firstIndex = currentIndex < 0
        ? 0
        : (currentIndex - 2).clamp(0, currentIndex).toInt();
    final visibleDashas = dashas.skip(firstIndex).take(6);

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        _SectionCard(
          title: data['name']?.toString() ?? 'Kundli',
          children: [
            _KeyValue(label: 'Lagna', value: lagna['rashi']?.toString() ?? '—'),
            _KeyValue(
                label: 'Moon sign',
                value: data['moon_sign']?.toString() ?? '—'),
            _KeyValue(
              label: 'Nakshatra',
              value: data['moon_nakshatra']?.toString() ?? '—',
            ),
          ],
        ),
        const SizedBox(height: 12),
        _SectionCard(
          title: 'Planetary positions',
          children: planets.entries.map((entry) {
            final value = entry.value as Map? ?? {};
            if (value['error'] != null) {
              return _KeyValue(
                  label: entry.key.toString(), value: 'Unavailable');
            }
            return _KeyValue(
              label: entry.key.toString(),
              value:
                  '${value['rashi'] ?? '—'} · ${value['degree'] ?? '—'}° · ${value['nakshatra'] ?? '—'}',
            );
          }).toList(),
        ),
        const SizedBox(height: 12),
        _SectionCard(
          title: 'Vimshottari Dasha',
          children: visibleDashas.map((dasha) {
            final current = dasha['is_current'] == true;
            return _KeyValue(
              label: '${dasha['planet'] ?? '—'}${current ? ' · Current' : ''}',
              value: '${dasha['start'] ?? '—'} – ${dasha['end'] ?? '—'}',
            );
          }).toList(),
        ),
      ],
    );
  }
}

class NumerologyPage extends StatefulWidget {
  const NumerologyPage({
    required this.api,
    required this.onGenerated,
    super.key,
  });

  final JyotishApi api;
  final ValueChanged<Map<String, dynamic>> onGenerated;

  @override
  State<NumerologyPage> createState() => _NumerologyPageState();
}

class _NumerologyPageState extends State<NumerologyPage> {
  final _formKey = GlobalKey<FormState>();
  final _name = TextEditingController();
  DateTime? _birthDate;
  Map<String, dynamic>? _report;
  bool _loading = false;

  @override
  void dispose() {
    _name.dispose();
    super.dispose();
  }

  Future<void> _generate() async {
    if (!_formKey.currentState!.validate()) return;
    if (_birthDate == null) {
      _showMessage('Select your birth date.');
      return;
    }
    setState(() => _loading = true);
    try {
      final date =
          '${_birthDate!.year.toString().padLeft(4, '0')}-${_birthDate!.month.toString().padLeft(2, '0')}-${_birthDate!.day.toString().padLeft(2, '0')}';
      final result = await widget.api.createNumerology(
        name: _name.text.trim(),
        birthDate: date,
      );
      if (!mounted) return;
      setState(() => _report = result);
      widget.onGenerated(result);
    } catch (error) {
      _showMessage(error.toString());
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  void _showMessage(String message) {
    ScaffoldMessenger.of(context)
        .showSnackBar(SnackBar(content: Text(message)));
  }

  @override
  Widget build(BuildContext context) => ListView(
        padding: const EdgeInsets.all(16),
        children: [
          const _PageIntro(
            icon: Icons.looks_two_outlined,
            title: 'Numerology',
            subtitle: 'Discover the patterns in your name and birth date.',
          ),
          Form(
            key: _formKey,
            child: Card(
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: Column(
                  children: [
                    TextFormField(
                      controller: _name,
                      textCapitalization: TextCapitalization.words,
                      decoration: const InputDecoration(labelText: 'Full name'),
                      validator: (value) =>
                          value == null || value.trim().isEmpty
                              ? 'Enter your name'
                              : null,
                    ),
                    const SizedBox(height: 10),
                    _PickerTile(
                      title: 'Birth date',
                      value: _birthDate == null
                          ? 'Select date'
                          : '${_birthDate!.year}-${_birthDate!.month.toString().padLeft(2, '0')}-${_birthDate!.day.toString().padLeft(2, '0')}',
                      onTap: () async {
                        final selected = await showDatePicker(
                          context: context,
                          initialDate: DateTime(2000),
                          firstDate: DateTime(1900),
                          lastDate: DateTime.now(),
                        );
                        if (selected != null) {
                          setState(() => _birthDate = selected);
                        }
                      },
                    ),
                    const SizedBox(height: 14),
                    SizedBox(
                      width: double.infinity,
                      child: FilledButton.icon(
                        onPressed: _loading ? null : _generate,
                        icon: _loading
                            ? const SizedBox(
                                width: 18,
                                height: 18,
                                child: CircularProgressIndicator(
                                  strokeWidth: 2,
                                ),
                              )
                            : const Icon(Icons.calculate_outlined),
                        label: Text(
                          _loading ? 'Calculating…' : 'Generate my report',
                        ),
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ),
          if (_report != null) ...[
            const SizedBox(height: 20),
            _NumerologyResult(data: _report!),
          ],
        ],
      );
}

class _NumerologyResult extends StatelessWidget {
  const _NumerologyResult({required this.data});

  final Map<String, dynamic> data;

  @override
  Widget build(BuildContext context) {
    final lifePath = data['life_path'] as Map? ?? {};
    return Column(
      children: [
        _SectionCard(
          title: 'Your numbers',
          children: [
            _KeyValue(
              label: 'Life path',
              value:
                  '${lifePath['number'] ?? '—'} · ${lifePath['meaning'] ?? ''}',
            ),
            _KeyValue(
                label: 'Destiny', value: '${data['destiny_number'] ?? '—'}'),
            _KeyValue(
                label: 'Soul urge',
                value: '${data['soul_urge_number'] ?? '—'}'),
            _KeyValue(
              label: 'Personality',
              value: '${data['personality_number'] ?? '—'}',
            ),
            _KeyValue(
                label: 'Birthday', value: '${data['birthday_number'] ?? '—'}'),
            _KeyValue(label: 'Power', value: '${data['power_number'] ?? '—'}'),
          ],
        ),
        const SizedBox(height: 12),
        _SectionCard(
          title: 'Lucky colors & gemstones',
          children: [
            _KeyValue(
              label: 'Colors',
              value: (data['lucky_colors'] as List? ?? const []).join(', '),
            ),
            _KeyValue(
              label: 'Gemstones',
              value: (data['lucky_gemstones'] as List? ?? const []).join(', '),
            ),
          ],
        ),
      ],
    );
  }
}

class ChatPage extends StatefulWidget {
  const ChatPage({
    required this.api,
    required this.kundli,
    required this.numerology,
    required this.chatCount,
    required this.freeLimit,
    required this.isPremium,
    required this.onChatCountChanged,
    super.key,
  });

  final JyotishApi api;
  final Map<String, dynamic>? kundli;
  final Map<String, dynamic>? numerology;
  final int chatCount;
  final int freeLimit;
  final bool isPremium;
  final ValueChanged<int> onChatCountChanged;

  @override
  State<ChatPage> createState() => _ChatPageState();
}

class _ChatPageState extends State<ChatPage> {
  final _input = TextEditingController();
  final _scrollController = ScrollController();
  final List<_ChatMessage> _messages = [
    const _ChatMessage(
      isUser: false,
      text: 'Namaste! Ask me about Vedic astrology, numerology, or your chart.',
    ),
  ];
  bool _sending = false;

  @override
  void dispose() {
    _input.dispose();
    _scrollController.dispose();
    super.dispose();
  }

  Future<void> _send() async {
    final text = _input.text.trim();
    if (text.isEmpty || _sending) return;
    setState(() {
      _sending = true;
      _messages.add(_ChatMessage(isUser: true, text: text));
      _input.clear();
    });
    _scrollToBottom();
    try {
      final response = await widget.api.sendMessage(
        message: text,
        kundli: widget.kundli ?? widget.api.cachedKundli,
        numerology: widget.numerology ?? widget.api.cachedNumerology,
      );
      if (!mounted) return;
      setState(() {
        _messages.add(
          _ChatMessage(
            isUser: false,
            text: response['response']?.toString() ?? 'No response received.',
          ),
        );
      });
      final count = response['chat_count'];
      if (count is int) widget.onChatCountChanged(count);
      _scrollToBottom();
    } catch (error) {
      if (mounted) {
        setState(() => _messages.add(
              _ChatMessage(isUser: false, text: 'Error: $error'),
            ));
        _scrollToBottom();
      }
    } finally {
      if (mounted) setState(() => _sending = false);
    }
  }

  void _scrollToBottom() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (_scrollController.hasClients) {
        _scrollController.animateTo(
          _scrollController.position.maxScrollExtent,
          duration: const Duration(milliseconds: 220),
          curve: Curves.easeOut,
        );
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    final remaining = widget.freeLimit < 0 || widget.isPremium
        ? 'Unlimited chats'
        : '${(widget.freeLimit - widget.chatCount).clamp(0, widget.freeLimit)} free chats remaining';
    final hasContext = widget.kundli != null ||
        widget.numerology != null ||
        widget.api.cachedKundli != null ||
        widget.api.cachedNumerology != null;

    return Column(
      children: [
        Card(
          margin: const EdgeInsets.fromLTRB(12, 10, 12, 0),
          child: Padding(
            padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 12),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  children: [
                    const Icon(Icons.auto_awesome, color: _gold, size: 17),
                    const SizedBox(width: 8),
                    Expanded(
                      child: Text(
                        remaining,
                        style: const TextStyle(fontWeight: FontWeight.w600),
                      ),
                    ),
                    if (hasContext)
                      const Icon(
                        Icons.verified_outlined,
                        color: _gold,
                        size: 18,
                        semanticLabel: 'Chart context loaded',
                      ),
                  ],
                ),
                const SizedBox(height: 5),
                const Text(
                  'Messages and selected chart details are sent to your configured AI provider.',
                  style: TextStyle(color: _muted, fontSize: 11, height: 1.3),
                ),
              ],
            ),
          ),
        ),
        if (!hasContext)
          const Padding(
            padding: EdgeInsets.fromLTRB(12, 8, 12, 0),
            child: Text(
              'Generate a Kundli or numerology report to personalize replies.',
              style: TextStyle(color: Colors.white60, fontSize: 12),
            ),
          ),
        Expanded(
          child: ListView.builder(
            controller: _scrollController,
            padding: const EdgeInsets.all(14),
            itemCount: _messages.length + (_sending ? 1 : 0),
            itemBuilder: (context, index) => index < _messages.length
                ? _MessageBubble(message: _messages[index])
                : const _TypingIndicator(),
          ),
        ),
        SafeArea(
          top: false,
          child: Padding(
            padding: const EdgeInsets.fromLTRB(12, 8, 12, 12),
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.end,
              children: [
                Expanded(
                  child: TextField(
                    controller: _input,
                    minLines: 1,
                    maxLines: 4,
                    textCapitalization: TextCapitalization.sentences,
                    textInputAction: TextInputAction.send,
                    onSubmitted: (_) => _send(),
                    decoration: const InputDecoration(
                      hintText: 'Ask your question…',
                      contentPadding:
                          EdgeInsets.symmetric(horizontal: 16, vertical: 12),
                    ),
                  ),
                ),
                const SizedBox(width: 8),
                IconButton.filled(
                  tooltip: 'Send message',
                  onPressed: _sending ? null : _send,
                  icon: _sending
                      ? const SizedBox(
                          width: 18,
                          height: 18,
                          child: CircularProgressIndicator(strokeWidth: 2),
                        )
                      : const Icon(Icons.send),
                ),
              ],
            ),
          ),
        ),
      ],
    );
  }
}

class _ChatMessage {
  const _ChatMessage({required this.isUser, required this.text});

  final bool isUser;
  final String text;
}

class _MessageBubble extends StatelessWidget {
  const _MessageBubble({required this.message});

  final _ChatMessage message;

  @override
  Widget build(BuildContext context) {
    final avatar = CircleAvatar(
      radius: 15,
      backgroundColor: message.isUser
          ? _saffron.withValues(alpha: 0.16)
          : const Color(0xFF36204F),
      foregroundColor: _gold,
      child: Icon(
        message.isUser ? Icons.person_outline : Icons.auto_awesome,
        size: 16,
      ),
    );
    final bubble = Flexible(
      child: Container(
        margin: const EdgeInsets.symmetric(vertical: 5),
        padding: const EdgeInsets.all(13),
        decoration: BoxDecoration(
          color: message.isUser ? const Color(0xFF583A7B) : _card,
          borderRadius: BorderRadius.circular(16),
          border: message.isUser
              ? null
              : const Border.fromBorderSide(BorderSide(color: Colors.white10)),
        ),
        child: SelectableText(message.text),
      ),
    );
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 2),
      child: Row(
        mainAxisAlignment:
            message.isUser ? MainAxisAlignment.end : MainAxisAlignment.start,
        crossAxisAlignment: CrossAxisAlignment.end,
        children: message.isUser
            ? [bubble, const SizedBox(width: 8), avatar]
            : [avatar, const SizedBox(width: 8), bubble],
      ),
    );
  }
}

class _TypingIndicator extends StatelessWidget {
  const _TypingIndicator();

  @override
  Widget build(BuildContext context) => const Padding(
        padding: EdgeInsets.only(left: 38, top: 4, bottom: 8),
        child: Row(
          children: [
            SizedBox(
              width: 14,
              height: 14,
              child: CircularProgressIndicator(strokeWidth: 2),
            ),
            SizedBox(width: 9),
            Text('JyotishAI is thinking…', style: TextStyle(color: _muted)),
          ],
        ),
      );
}

class _PickerTile extends StatelessWidget {
  const _PickerTile({
    required this.title,
    required this.value,
    required this.onTap,
    this.icon = Icons.calendar_month_outlined,
  });

  final String title;
  final String value;
  final VoidCallback onTap;
  final IconData icon;

  @override
  Widget build(BuildContext context) => Card(
        clipBehavior: Clip.antiAlias,
        child: ListTile(
          contentPadding:
              const EdgeInsets.symmetric(horizontal: 14, vertical: 3),
          title: Text(title),
          subtitle: Text(value, style: const TextStyle(color: _muted)),
          trailing: Icon(icon, color: _gold),
          onTap: onTap,
        ),
      );
}

class _SectionCard extends StatelessWidget {
  const _SectionCard({required this.title, required this.children});

  final String title;
  final List<Widget> children;

  @override
  Widget build(BuildContext context) => Card(
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                title,
                style: Theme.of(context).textTheme.titleMedium?.copyWith(
                      color: _gold,
                      fontWeight: FontWeight.bold,
                    ),
              ),
              const SizedBox(height: 10),
              ...children,
            ],
          ),
        ),
      );
}

class _KeyValue extends StatelessWidget {
  const _KeyValue({required this.label, required this.value});

  final String label;
  final String value;

  @override
  Widget build(BuildContext context) => Padding(
        padding: const EdgeInsets.symmetric(vertical: 5),
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            SizedBox(
              width: 105,
              child: Text(label, style: const TextStyle(color: _muted)),
            ),
            Expanded(child: Text(value)),
          ],
        ),
      );
}

class _ErrorCard extends StatelessWidget {
  const _ErrorCard({required this.message, required this.onRetry});

  final String message;
  final VoidCallback onRetry;

  @override
  Widget build(BuildContext context) => Card(
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(
            children: [
              Text(message),
              const SizedBox(height: 8),
              TextButton.icon(
                onPressed: onRetry,
                icon: const Icon(Icons.refresh),
                label: const Text('Retry'),
              ),
            ],
          ),
        ),
      );
}
