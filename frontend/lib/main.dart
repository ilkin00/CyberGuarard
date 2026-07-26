import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:cyberguard/providers/auth_provider.dart';
import 'package:cyberguard/providers/news_provider.dart';
import 'package:cyberguard/providers/wallet_provider.dart';
import 'package:cyberguard/screens/splash_screen.dart';
import 'package:cyberguard/screens/home_screen.dart';
import 'package:cyberguard/screens/login_screen.dart';

void main() {
  runApp(const CyberGuardApp());
}

class CyberGuardApp extends StatelessWidget {
  const CyberGuardApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MultiProvider(
      providers: [
        ChangeNotifierProvider(create: (_) => AuthProvider()),
        ChangeNotifierProvider(create: (_) => NewsProvider()),
        ChangeNotifierProvider(create: (_) => WalletProvider()),
      ],
      child: MaterialApp(
        title: 'CyberGuard Haber',
        debugShowCheckedModeBanner: false,
        theme: ThemeData(
          primarySwatch: Colors.blue,
          fontFamily: 'Roboto',
          useMaterial3: true,
        ),
        home: const SplashScreen(),
        routes: {
          '/home': (context) => const HomeScreen(),
          '/login': (context) => const LoginScreen(),
        },
      ),
    );
  }
}
