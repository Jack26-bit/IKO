// This is a basic Flutter widget test for IKO app.
//
// To perform an interaction with a widget in your test, use the WidgetTester
// utility in the flutter_test package. For example, you can send tap and scroll
// gestures. You can also use WidgetTester to find child widgets in the widget
// tree, read text, and verify that the values of widget properties are correct.

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:iko/main.dart';

void main() {
  testWidgets('IKO app launches and shows welcome screen', (WidgetTester tester) async {
    // Build our app and trigger a frame.
    await tester.pumpWidget(const ProviderScope(child: IkoApp()));

    // Verify that the welcome screen loads with IKO branding.
    expect(find.text('IKO'), findsOneWidget);
    expect(find.text('MASTER PATH'), findsOneWidget);
    expect(find.text('ENTER THE VAULT  \u2192'), findsOneWidget);
  });
}