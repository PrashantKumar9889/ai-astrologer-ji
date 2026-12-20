import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'package:jyotishai_app/main.dart';

void main() {
  testWidgets('JyotishAI opens with its primary navigation', (tester) async {
    SharedPreferences.setMockInitialValues({});

    await tester.pumpWidget(const JyotishAiApp());

    expect(find.text('JyotishAI'), findsOneWidget);
    expect(find.byType(NavigationBar), findsOneWidget);
    expect(find.text('Panchang'), findsOneWidget);
    expect(find.text('Kundli'), findsOneWidget);
    expect(find.text('Numbers'), findsOneWidget);
    expect(find.text('Chat'), findsOneWidget);
  });
}
