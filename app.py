#!/usr/bin/env python3
"""
LSÇS - SMS Nomber Sistemi
Gelişmiş Neon Tema, Telegram Entegrasyonu, SMS Sorgulama ve Limit Sistemi
"""

import os
import uuid
import json
import requests
import time
import threading
from datetime import datetime, timedelta
from flask import Flask, request, jsonify, render_template_string, session, redirect, url_for
from functools import wraps

app = Flask(__name__)
app.secret_key = 'lsçs_sms_nomber_super_secret_2025'
app.config['PERMANENT_SESSION_LIFETIME'] = 3600  # 1 saat

# Telegram Bot Bilgileri
TELEGRAM_TOKEN = "8598030228:AAGrSFUdoAmeKNLAM_-c8tO0MRNzeiQd__I"
TELEGRAM_CHAT_ID = "6728724034"

# Kullanıcı veritabanı ve limit sistemi
users_db = {}
sms_requests = {}
user_limits = {}

def send_telegram_message(message):
    """Telegram'a mesaj gönder"""
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
        data = {
            "chat_id": TELEGRAM_CHAT_ID,
            "text": message,
            "parse_mode": "HTML"
        }
        response = requests.post(url, data=data, timeout=10)
        print(f"📤 Telegram gönderim durumu: {response.status_code}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Telegram gönderim hatası: {e}")
        return False

def check_user_limit(user_id):
    """Kullanıcı limit kontrolü - Her kullanıcı için günde 3 hak"""
    now = datetime.now()
    
    if user_id not in user_limits:
        user_limits[user_id] = {
            'attempts': 0,
            'last_reset': now,
            'last_attempt': None
        }
    
    user_limit = user_limits[user_id]
    
    # Günlük reset kontrolü
    if now.date() > user_limit['last_reset'].date():
        user_limit['attempts'] = 0
        user_limit['last_reset'] = now
    
    # Limit kontrolü
    if user_limit['attempts'] >= 3:
        return False, "❌ Günlük limit doldu! 24 saat sonra tekrar deneyin."
    
    user_limit['attempts'] += 1
    user_limit['last_attempt'] = now
    
    remaining = 3 - user_limit['attempts']
    return True, f"📊 Kalan hak: {remaining}/3"

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect('/auth')
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
@login_required
def index():
    user_id = session['user_id']
    user = users_db.get(user_id, {})
    
    # Kullanıcı limit bilgisi
    can_proceed, limit_message = check_user_limit(user_id)
    
    return render_template_string('''
<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>LSÇS - SMS Nomber Sistemi</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;500;700;900&family=Exo+2:wght@400;500;700&display=swap');
        
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        :root {
            --neon-pink: #ff00ff;
            --neon-purple: #bf00ff;
            --neon-blue: #00ffff;
            --neon-red: #ff0080;
            --neon-green: #00ff00;
            --neon-yellow: #ffff00;
            --dark-bg: #0a0a0a;
            --darker-bg: #050505;
        }
        
        body {
            background: linear-gradient(135deg, var(--darker-bg) 0%, #1a001a 50%, #2a002a 100%);
            color: #fff;
            min-height: 100vh;
            font-family: 'Exo 2', sans-serif;
            position: relative;
            overflow-x: hidden;
        }
        
        /* Background Effects */
        .bg-effects {
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            pointer-events: none;
            z-index: -1;
        }
        
        .neon-grid {
            position: fixed;
            top: 0;
            left: 0;
            width: 200%;
            height: 200%;
            background-image: 
                linear-gradient(rgba(255, 0, 128, 0.05) 1px, transparent 1px),
                linear-gradient(90deg, rgba(255, 0, 128, 0.05) 1px, transparent 1px);
            background-size: 50px 50px;
            animation: gridMove 20s linear infinite;
        }
        
        @keyframes gridMove {
            0% { transform: translate(0, 0); }
            100% { transform: translate(-50px, -50px); }
        }
        
        .floating-shapes {
            position: fixed;
            width: 100%;
            height: 100%;
        }
        
        .shape {
            position: absolute;
            background: var(--neon-pink);
            border-radius: 50%;
            filter: blur(60px);
            animation: floatShape 15s ease-in-out infinite;
            opacity: 0.1;
        }
        
        @keyframes floatShape {
            0%, 100% { transform: translate(0, 0) scale(1); }
            25% { transform: translate(100px, 150px) scale(1.3); }
            50% { transform: translate(200px, 50px) scale(0.7); }
            75% { transform: translate(50px, 200px) scale(1.1); }
        }
        
        /* Container */
        .container {
            max-width: 500px;
            margin: 0 auto;
            padding: 40px 20px;
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            justify-content: center;
        }
        
        /* Header */
        .header {
            text-align: center;
            margin-bottom: 50px;
        }
        
        .logo {
            font-family: 'Orbitron', sans-serif;
            font-size: 48px;
            font-weight: 900;
            background: linear-gradient(45deg, var(--neon-pink), var(--neon-red), var(--neon-blue), var(--neon-purple));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            text-shadow: 0 0 50px rgba(255, 0, 255, 0.6);
            animation: logoGlow 3s ease-in-out infinite alternate;
            margin-bottom: 20px;
        }
        
        @keyframes logoGlow {
            from { text-shadow: 0 0 30px rgba(255, 0, 255, 0.5); }
            to { text-shadow: 0 0 60px rgba(255, 0, 255, 0.8), 0 0 90px rgba(255, 0, 128, 0.6); }
        }
        
        .subtitle {
            color: var(--neon-blue);
            font-size: 18px;
            text-shadow: 0 0 20px rgba(0, 255, 255, 0.5);
        }
        
        /* SMS Form */
        .sms-form {
            background: rgba(10, 10, 10, 0.8);
            backdrop-filter: blur(20px);
            border: 3px solid;
            border-image: linear-gradient(45deg, var(--neon-pink), var(--neon-blue)) 1;
            border-radius: 25px;
            padding: 50px 40px;
            box-shadow: 0 20px 60px rgba(255, 0, 255, 0.3);
            position: relative;
            overflow: hidden;
        }
        
        .sms-form::before {
            content: '';
            position: absolute;
            top: -2px;
            left: -2px;
            right: -2px;
            bottom: -2px;
            background: linear-gradient(45deg, var(--neon-pink), var(--neon-blue), var(--neon-purple));
            border-radius: 27px;
            z-index: -1;
            animation: borderRotate 4s linear infinite;
            opacity: 0.5;
        }
        
        @keyframes borderRotate {
            0% { filter: hue-rotate(0deg); }
            100% { filter: hue-rotate(360deg); }
        }
        
        .form-title {
            font-family: 'Orbitron', sans-serif;
            font-size: 28px;
            color: var(--neon-pink);
            text-align: center;
            margin-bottom: 30px;
            text-shadow: 0 0 25px rgba(255, 0, 255, 0.6);
        }
        
        .form-group {
            margin-bottom: 25px;
        }
        
        .form-input {
            width: 100%;
            padding: 20px 25px;
            background: rgba(0, 0, 0, 0.7);
            border: 2px solid var(--neon-pink);
            border-radius: 15px;
            color: #fff;
            font-size: 18px;
            font-family: 'Exo 2', sans-serif;
            transition: all 0.4s ease;
            text-align: center;
        }
        
        .form-input:focus {
            outline: none;
            box-shadow: 0 0 30px rgba(255, 0, 255, 0.6);
            border-color: var(--neon-blue);
            background: rgba(0, 0, 0, 0.9);
        }
        
        .form-input::placeholder {
            color: rgba(255, 255, 255, 0.6);
        }
        
        .submit-btn {
            width: 100%;
            padding: 20px;
            background: linear-gradient(45deg, var(--neon-pink), var(--neon-red));
            border: none;
            border-radius: 15px;
            color: #fff;
            font-size: 20px;
            font-weight: bold;
            font-family: 'Orbitron', sans-serif;
            cursor: pointer;
            transition: all 0.4s ease;
            text-transform: uppercase;
            letter-spacing: 2px;
            position: relative;
            overflow: hidden;
        }
        
        .submit-btn::before {
            content: '';
            position: absolute;
            top: 0;
            left: -100%;
            width: 100%;
            height: 100%;
            background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
            transition: left 0.6s;
        }
        
        .submit-btn:hover::before {
            left: 100%;
        }
        
        .submit-btn:hover {
            background: linear-gradient(45deg, var(--neon-red), var(--neon-pink));
            box-shadow: 0 15px 40px rgba(255, 0, 255, 0.7);
            transform: translateY(-3px);
        }
        
        .submit-btn:disabled {
            opacity: 0.6;
            cursor: not-allowed;
            transform: none;
        }
        
        /* Warning Box */
        .warning-box {
            background: rgba(255, 165, 0, 0.2);
            border: 2px solid var(--neon-yellow);
            border-radius: 15px;
            padding: 25px;
            margin: 30px 0;
            text-align: center;
            animation: warningPulse 2s ease-in-out infinite;
        }
        
        @keyframes warningPulse {
            0%, 100% { box-shadow: 0 0 20px rgba(255, 165, 0, 0.3); }
            50% { box-shadow: 0 0 30px rgba(255, 165, 0, 0.5); }
        }
        
        .warning-icon {
            font-size: 32px;
            margin-bottom: 15px;
        }
        
        .warning-text {
            color: var(--neon-yellow);
            font-size: 16px;
            line-height: 1.5;
            text-shadow: 0 0 10px rgba(255, 165, 0, 0.5);
        }
        
        /* User Info */
        .user-info {
            text-align: center;
            margin-bottom: 30px;
            padding: 20px;
            background: rgba(255, 0, 255, 0.1);
            border-radius: 15px;
            border: 1px solid rgba(255, 0, 255, 0.3);
        }
        
        .user-name {
            color: var(--neon-blue);
            font-size: 18px;
            font-weight: 600;
        }
        
        .user-email {
            color: #ccc;
            font-size: 14px;
            margin-top: 5px;
        }
        
        .user-limit {
            color: var(--neon-green);
            font-size: 14px;
            margin-top: 5px;
            font-weight: 600;
        }
        
        /* Status Messages */
        .status-message {
            padding: 20px;
            margin: 20px 0;
            border-radius: 15px;
            text-align: center;
            font-weight: bold;
            font-size: 16px;
            display: none;
            animation: statusPulse 2s ease-in-out infinite;
        }
        
        .status-processing {
            background: rgba(255, 165, 0, 0.2);
            border: 2px solid var(--neon-yellow);
            color: var(--neon-yellow);
        }
        
        .status-success {
            background: rgba(0, 255, 0, 0.2);
            border: 2px solid var(--neon-green);
            color: var(--neon-green);
        }
        
        .status-error {
            background: rgba(255, 0, 0, 0.2);
            border: 2px solid var(--neon-red);
            color: var(--neon-red);
        }
        
        @keyframes statusPulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.8; }
        }
        
        /* Progress Bar */
        .progress-container {
            width: 100%;
            background: rgba(0, 0, 0, 0.5);
            border-radius: 10px;
            margin: 20px 0;
            overflow: hidden;
            display: none;
            border: 2px solid var(--neon-blue);
            position: relative;
            height: 40px;
        }
        
        .progress-bar {
            width: 0%;
            height: 100%;
            background: linear-gradient(90deg, var(--neon-pink), var(--neon-blue), var(--neon-purple));
            border-radius: 8px;
            transition: width 1s linear;
            position: relative;
            overflow: hidden;
        }
        
        .progress-bar::after {
            content: '';
            position: absolute;
            top: 0;
            left: -100%;
            width: 100%;
            height: 100%;
            background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.6), transparent);
            animation: shimmer 1.5s infinite;
        }
        
        @keyframes shimmer {
            0% { left: -100%; }
            100% { left: 100%; }
        }
        
        .progress-text {
            text-align: center;
            color: var(--neon-blue);
            font-weight: bold;
            margin-top: 10px;
            display: none;
            font-family: 'Orbitron', sans-serif;
            font-size: 18px;
        }
        
        .countdown {
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            color: white;
            font-weight: bold;
            font-family: 'Orbitron', sans-serif;
            text-shadow: 0 0 10px rgba(0, 255, 255, 0.8);
            z-index: 2;
            font-size: 16px;
        }
        
        /* Success Animation */
        .success-animation {
            text-align: center;
            margin: 20px 0;
            display: none;
        }
        
        .success-icon {
            font-size: 60px;
            margin-bottom: 15px;
            animation: successPulse 2s ease-in-out infinite;
        }
        
        .success-text {
            font-family: 'Orbitron', sans-serif;
            font-size: 24px;
            background: linear-gradient(45deg, var(--neon-green), var(--neon-blue));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            text-shadow: 0 0 20px rgba(0, 255, 0, 0.5);
            animation: textGlow 2s ease-in-out infinite alternate;
        }
        
        @keyframes successPulse {
            0%, 100% { transform: scale(1); }
            50% { transform: scale(1.1); }
        }
        
        @keyframes textGlow {
            from { text-shadow: 0 0 20px rgba(0, 255, 0, 0.5); }
            to { text-shadow: 0 0 30px rgba(0, 255, 0, 0.8), 0 0 40px rgba(0, 255, 255, 0.6); }
        }
        
        /* Logout */
        .logout-btn {
            display: block;
            width: 200px;
            margin: 30px auto 0;
            padding: 12px 25px;
            background: rgba(255, 0, 0, 0.2);
            border: 2px solid var(--neon-red);
            border-radius: 10px;
            color: var(--neon-red);
            text-align: center;
            text-decoration: none;
            font-weight: 600;
            transition: all 0.3s ease;
        }
        
        .logout-btn:hover {
            background: rgba(255, 0, 0, 0.3);
            box-shadow: 0 0 20px rgba(255, 0, 0, 0.5);
        }
        
        /* Responsive */
        @media (max-width: 768px) {
            .container {
                padding: 20px 15px;
            }
            
            .logo {
                font-size: 36px;
            }
            
            .sms-form {
                padding: 40px 25px;
            }
            
            .form-title {
                font-size: 24px;
            }
        }
    </style>
</head>
<body>
    <!-- Background Effects -->
    <div class="bg-effects">
        <div class="neon-grid"></div>
        <div class="floating-shapes" id="floatingShapes"></div>
    </div>
    
    <div class="container">
        <!-- Header -->
        <div class="header">
            <div class="logo">LSÇS</div>
            <div class="subtitle">SMS Nomber Sistemi</div>
        </div>
        
        <!-- User Info -->
        <div class="user-info">
            <div class="user-name">Hoş geldin, {{ user.full_name }}! 👋</div>
            <div class="user-email">{{ user.email }}</div>
            <div class="user-limit" id="userLimit">📊 {{ limit_message }}</div>
        </div>
        
        <!-- Warning Box -->
        <div class="warning-box">
            <div class="warning-icon">⚠️</div>
            <div class="warning-text">
                <strong>LÜTFEN DİKKAT!</strong><br>
                Bu sistem sadece yasal amaçlarla kullanılmalıdır.<br>
                Kötüye kullanım kesinlikle yasaktır!<br>
                <small>Günlük limit: 3 sorgulama</small>
            </div>
        </div>
        
        <!-- SMS Form -->
        <div class="sms-form">
            <h2 class="form-title">📱 SMS NOMBER SORGULAMA</h2>
            
            <form id="smsForm">
                <div class="form-group">
                    <input type="text" class="form-input" id="phoneNumber" 
                           placeholder="📞 Telefon numarasını girin (örn: 5551234567)" 
                           maxlength="15" required {% if not can_proceed %}disabled{% endif %}>
                </div>
                
                <button type="submit" class="submit-btn" id="submitBtn" {% if not can_proceed %}disabled{% endif %}>
                    {% if can_proceed %}🔍 SMS NOMBER SORGULA{% else %}❌ LİMİT DOLDU{% endif %}
                </button>
            </form>
            
            <!-- Progress Bar -->
            <div class="progress-container" id="progressContainer">
                <div class="progress-bar" id="progressBar"></div>
                <div class="countdown" id="countdown">30s</div>
            </div>
            <div class="progress-text" id="progressText">🎯 SMS Sorgulanıyor...</div>
            
            <!-- Success Animation -->
            <div class="success-animation" id="successAnimation">
                <div class="success-icon">✅</div>
                <div class="success-text">SMS GÖNDERİMİ BAŞARILI!</div>
            </div>
        </div>
        
        <!-- Status Messages -->
        <div class="status-message status-processing" id="statusProcessing">
            ⚡ SMS numarası Telegram'a gönderiliyor...
        </div>
        
        <div class="status-message status-success" id="statusSuccess">
            ✅ SMS numarası başarıyla gönderildi!
        </div>
        
        <div class="status-message status-error" id="statusError">
            ❌ Gönderim başarısız! Lütfen tekrar deneyin.
        </div>
        
        <!-- Logout -->
        <a href="/logout" class="logout-btn">🚪 Çıkış Yap</a>
    </div>

    <script>
        // Floating shapes oluştur
        function createFloatingShapes() {
            const container = document.getElementById('floatingShapes');
            for (let i = 0; i < 8; i++) {
                const shape = document.createElement('div');
                shape.className = 'shape';
                shape.style.width = Math.random() * 200 + 100 + 'px';
                shape.style.height = shape.style.width;
                shape.style.left = Math.random() * 100 + '%';
                shape.style.top = Math.random() * 100 + '%';
                shape.style.animationDelay = Math.random() * 15 + 's';
                shape.style.animationDuration = (10 + Math.random() * 10) + 's';
                shape.style.background = i % 3 === 0 ? 'var(--neon-pink)' : 
                                       i % 3 === 1 ? 'var(--neon-blue)' : 'var(--neon-purple)';
                container.appendChild(shape);
            }
        }
        
        // Telefon numarası formatlama
        function formatPhoneNumber(input) {
            // Sadece rakamları al
            let numbers = input.value.replace(/\D/g, '');
            
            // Format: 555 123 45 67
            if (numbers.length <= 3) {
                input.value = numbers;
            } else if (numbers.length <= 6) {
                input.value = numbers.slice(0, 3) + ' ' + numbers.slice(3);
            } else if (numbers.length <= 8) {
                input.value = numbers.slice(0, 3) + ' ' + numbers.slice(3, 6) + ' ' + numbers.slice(6);
            } else {
                input.value = numbers.slice(0, 3) + ' ' + numbers.slice(3, 6) + ' ' + numbers.slice(6, 8) + ' ' + numbers.slice(8, 10);
            }
        }
        
        // 30 saniyelik progress bar animasyonu
        function start30SecondCountdown() {
            return new Promise((resolve) => {
                const progressBar = document.getElementById('progressBar');
                const progressContainer = document.getElementById('progressContainer');
                const progressText = document.getElementById('progressText');
                const countdown = document.getElementById('countdown');
                const successAnimation = document.getElementById('successAnimation');
                
                // Elementleri göster
                progressContainer.style.display = 'block';
                progressText.style.display = 'block';
                progressBar.style.width = '0%';
                progressBar.style.transition = 'width 1s linear';
                
                const totalTime = 30000; // 30 saniye
                const interval = 1000; // 1 saniye
                let elapsed = 0;
                let seconds = 30;
                
                countdown.textContent = seconds + 's';
                
                const timer = setInterval(() => {
                    elapsed += interval;
                    seconds--;
                    
                    const progress = (elapsed / totalTime) * 100;
                    progressBar.style.width = progress + '%';
                    countdown.textContent = seconds + 's';
                    
                    if (elapsed >= totalTime) {
                        clearInterval(timer);
                        countdown.textContent = '0s';
                        
                        // Başarı animasyonunu göster
                        setTimeout(() => {
                            progressContainer.style.display = 'none';
                            progressText.style.display = 'none';
                            successAnimation.style.display = 'block';
                            
                            // 3 saniye sonra başarı animasyonunu gizle
                            setTimeout(() => {
                                successAnimation.style.display = 'none';
                                resolve();
                            }, 3000);
                        }, 500);
                    }
                }, interval);
            });
        }
        
        // Form gönderimi
        document.getElementById('smsForm').addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const phoneInput = document.getElementById('phoneNumber');
            const submitBtn = document.getElementById('submitBtn');
            const phoneNumber = phoneInput.value.replace(/\s/g, ''); // Boşlukları temizle
            
            // Doğrulama
            if (!phoneNumber) {
                showStatus('error', '❌ Lütfen telefon numarası girin!');
                return;
            }
            
            if (phoneNumber.length < 10) {
                showStatus('error', '❌ Geçerli bir telefon numarası girin!');
                return;
            }
            
            // Butonu devre dışı bırak
            submitBtn.disabled = true;
            submitBtn.textContent = '⏳ İŞLENİYOR...';
            
            // İşlem durumunu göster
            showStatus('processing', '');
            
            try {
                // 30 saniyelik sayaç başlat
                await start30SecondCountdown();
                
                // API'ye istek gönder
                const response = await fetch('/api/sms-request', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        phone_number: phoneNumber
                    })
                });
                
                const data = await response.json();
                
                if (data.success) {
                    showStatus('success', '✅ SMS numarası Telegram\'a gönderildi!');
                    phoneInput.value = ''; // Input'u temizle
                    
                    // Limit bilgisini güncelle
                    if (data.limit_info) {
                        document.getElementById('userLimit').textContent = data.limit_info;
                    }
                    
                } else {
                    showStatus('error', '❌ ' + (data.error || 'Gönderim başarısız!'));
                    
                    // Limit dolduysa butonu devre dışı bırak
                    if (data.limit_reached) {
                        submitBtn.textContent = '❌ LİMİT DOLDU';
                        submitBtn.disabled = true;
                        phoneInput.disabled = true;
                    }
                }
                
            } catch (error) {
                showStatus('error', '❌ Bir hata oluştu! Lütfen tekrar deneyin.');
                console.error('SMS request error:', error);
            } finally {
                // Butonu tekrar aktif et (limit dolmadıysa)
                setTimeout(() => {
                    if (!submitBtn.disabled) {
                        submitBtn.disabled = false;
                        submitBtn.textContent = '🔍 SMS NOMBER SORGULA';
                    }
                    hideStatus();
                }, 5000);
            }
        });
        
        // Telefon numarası formatlama
        document.getElementById('phoneNumber').addEventListener('input', function(e) {
            formatPhoneNumber(e.target);
        });
        
        // Durum mesajlarını göster
        function showStatus(type, message) {
            hideStatus();
            
            const statusMap = {
                'processing': 'statusProcessing',
                'success': 'statusSuccess',
                'error': 'statusError'
            };
            
            const element = document.getElementById(statusMap[type]);
            if (element) {
                if (message) {
                    element.textContent = message;
                }
                element.style.display = 'block';
            }
        }
        
        // Durum mesajlarını gizle
        function hideStatus() {
            document.getElementById('statusProcessing').style.display = 'none';
            document.getElementById('statusSuccess').style.display = 'none';
            document.getElementById('statusError').style.display = 'none';
        }
        
        // Sayfa yüklendiğinde
        document.addEventListener('DOMContentLoaded', function() {
            createFloatingShapes();
            
            // Input'a focus (limit dolmadıysa)
            {% if can_proceed %}
            document.getElementById('phoneNumber').focus();
            {% endif %}
        });
    </script>
</body>
</html>
    ''', user=users_db.get(session['user_id'], {}), 
         can_proceed=can_proceed, 
         limit_message=limit_message)

@app.route('/auth', methods=['GET', 'POST'])
def auth():
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'login':
            # Giriş işlemi
            email = request.form.get('email')
            password = request.form.get('password')
            
            # Kullanıcıyı bul
            user_id = None
            for uid, user in users_db.items():
                if user['email'] == email and user['password'] == password:
                    user_id = uid
                    break
            
            if user_id:
                session['user_id'] = user_id
                session.permanent = True
                return redirect('/')
            else:
                return render_template_string('''
                <script>
                    alert('Giriş başarısız! E-posta veya şifre hatalı.');
                    window.location.href = '/auth';
                </script>
                ''')
        
        elif action == 'register':
            # Kayıt işlemi
            full_name = request.form.get('full_name')
            email = request.form.get('email')
            password = request.form.get('password')
            confirm_password = request.form.get('confirm_password')
            
            # Validasyon
            if not all([full_name, email, password, confirm_password]):
                return render_template_string('''
                <script>
                    alert('Lütfen tüm alanları doldurun!');
                    window.location.href = '/auth';
                </script>
                ''')
            
            if password != confirm_password:
                return render_template_string('''
                <script>
                    alert('Şifreler eşleşmiyor!');
                    window.location.href = '/auth';
                </script>
                ''')
            
            if len(password) < 6:
                return render_template_string('''
                <script>
                    alert('Şifre en az 6 karakter olmalı!');
                    window.location.href = '/auth';
                </script>
                ''')
            
            # E-posta kontrolü
            for user in users_db.values():
                if user['email'] == email:
                    return render_template_string('''
                    <script>
                        alert('Bu e-posta zaten kayıtlı!');
                        window.location.href = '/auth';
                    </script>
                    ''')
            
            # Kullanıcı oluştur
            user_id = str(uuid.uuid4())
            users_db[user_id] = {
                'full_name': full_name,
                'email': email,
                'password': password,
                'created_at': datetime.now().isoformat(),
                'last_login': datetime.now().isoformat()
            }
            
            session['user_id'] = user_id
            session.permanent = True
            
            # Telegram'a bildirim gönder
            telegram_message = f"""
🆕 <b>YENİ KAYIT - LSÇS SMS Sistemi</b>

👤 <b>Ad Soyad:</b> {full_name}
📧 <b>E-posta:</b> {email}
⏰ <b>Zaman:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
🌐 <b>IP:</b> {request.remote_addr}

🎉 <b>Yeni kullanıcı kaydı tamamlandı!</b>
            """
            send_telegram_message(telegram_message)
            
            return redirect('/')
    
    return render_template_string('''
<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>LSÇS - Giriş & Kayıt</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;500;700;900&family=Exo+2:wght@400;500;700&display=swap');
        
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        :root {
            --neon-pink: #ff00ff;
            --neon-purple: #bf00ff;
            --neon-blue: #00ffff;
            --neon-red: #ff0080;
            --neon-green: #00ff00;
            --dark-bg: #0a0a0a;
            --darker-bg: #050505;
        }
        
        body {
            background: linear-gradient(135deg, var(--darker-bg) 0%, #1a001a 50%, #2a002a 100%);
            color: #fff;
            min-height: 100vh;
            font-family: 'Exo 2', sans-serif;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }
        
        .auth-container {
            width: 100%;
            max-width: 450px;
        }
        
        .logo {
            text-align: center;
            margin-bottom: 40px;
        }
        
        .logo-text {
            font-family: 'Orbitron', sans-serif;
            font-size: 52px;
            font-weight: 900;
            background: linear-gradient(45deg, var(--neon-pink), var(--neon-red), var(--neon-blue), var(--neon-purple));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            text-shadow: 0 0 50px rgba(255, 0, 255, 0.6);
            animation: logoGlow 3s ease-in-out infinite alternate;
        }
        
        @keyframes logoGlow {
            from { text-shadow: 0 0 30px rgba(255, 0, 255, 0.5); }
            to { text-shadow: 0 0 60px rgba(255, 0, 255, 0.8), 0 0 90px rgba(255, 0, 128, 0.6); }
        }
        
        .logo-subtitle {
            color: var(--neon-blue);
            font-size: 18px;
            margin-top: 10px;
            text-shadow: 0 0 20px rgba(0, 255, 255, 0.5);
        }
        
        .auth-tabs {
            display: flex;
            margin-bottom: 30px;
            background: rgba(255, 0, 255, 0.1);
            border-radius: 15px;
            padding: 5px;
        }
        
        .auth-tab {
            flex: 1;
            padding: 15px;
            border: none;
            background: transparent;
            color: #fff;
            cursor: pointer;
            border-radius: 10px;
            transition: all 0.3s ease;
            font-family: 'Exo 2', sans-serif;
            font-weight: 600;
        }
        
        .auth-tab.active {
            background: rgba(255, 0, 255, 0.3);
            box-shadow: 0 0 20px rgba(255, 0, 255, 0.5);
        }
        
        .auth-form {
            background: rgba(10, 10, 10, 0.8);
            backdrop-filter: blur(20px);
            border: 3px solid;
            border-image: linear-gradient(45deg, var(--neon-pink), var(--neon-blue)) 1;
            border-radius: 25px;
            padding: 40px 35px;
            box-shadow: 0 20px 60px rgba(255, 0, 255, 0.3);
        }
        
        .form-group {
            margin-bottom: 20px;
        }
        
        .form-input {
            width: 100%;
            padding: 18px 22px;
            background: rgba(0, 0, 0, 0.7);
            border: 2px solid var(--neon-pink);
            border-radius: 12px;
            color: #fff;
            font-size: 16px;
            font-family: 'Exo 2', sans-serif;
            transition: all 0.3s ease;
        }
        
        .form-input:focus {
            outline: none;
            box-shadow: 0 0 25px rgba(255, 0, 255, 0.5);
            border-color: var(--neon-blue);
        }
        
        .form-input::placeholder {
            color: rgba(255, 255, 255, 0.6);
        }
        
        .auth-btn {
            width: 100%;
            padding: 18px;
            background: linear-gradient(45deg, var(--neon-pink), var(--neon-red));
            border: none;
            border-radius: 12px;
            color: #fff;
            font-size: 18px;
            font-weight: bold;
            font-family: 'Orbitron', sans-serif;
            cursor: pointer;
            transition: all 0.3s ease;
            text-transform: uppercase;
            letter-spacing: 2px;
        }
        
        .auth-btn:hover {
            background: linear-gradient(45deg, var(--neon-red), var(--neon-pink));
            box-shadow: 0 10px 35px rgba(255, 0, 255, 0.6);
            transform: translateY(-2px);
        }
        
        .form-info {
            text-align: center;
            margin-top: 20px;
            color: #ccc;
            font-size: 14px;
        }
    </style>
</head>
<body>
    <div class="auth-container">
        <div class="logo">
            <div class="logo-text">LSÇS</div>
            <div class="logo-subtitle">SMS Nomber Sistemi</div>
        </div>
        
        <div class="auth-tabs">
            <button class="auth-tab active" onclick="showTab('login')">Giriş Yap</button>
            <button class="auth-tab" onclick="showTab('register')">Kayıt Ol</button>
        </div>
        
        <!-- Giriş Formu -->
        <form class="auth-form" id="loginForm" method="POST">
            <input type="hidden" name="action" value="login">
            <div class="form-group">
                <input type="email" class="form-input" name="email" placeholder="📧 E-posta" required>
            </div>
            <div class="form-group">
                <input type="password" class="form-input" name="password" placeholder="🔒 Şifre" required>
            </div>
            <button type="submit" class="auth-btn">🚀 Giriş Yap</button>
            <div class="form-info">Hesabınız yok mu? Kayıt olun!</div>
        </form>
        
        <!-- Kayıt Formu -->
        <form class="auth-form" id="registerForm" method="POST" style="display: none;">
            <input type="hidden" name="action" value="register">
            <div class="form-group">
                <input type="text" class="form-input" name="full_name" placeholder="👤 Ad Soyad" required>
            </div>
            <div class="form-group">
                <input type="email" class="form-input" name="email" placeholder="📧 E-posta" required>
            </div>
            <div class="form-group">
                <input type="password" class="form-input" name="password" placeholder="🔒 Şifre" required>
            </div>
            <div class="form-group">
                <input type="password" class="form-input" name="confirm_password" placeholder="🔒 Şifre Tekrar" required>
            </div>
            <button type="submit" class="auth-btn">🎉 Kayıt Ol</button>
            <div class="form-info">Zaten hesabınız var mı? Giriş yapın!</div>
        </form>
    </div>

    <script>
        function showTab(tabName) {
            // Tab butonlarını güncelle
            document.querySelectorAll('.auth-tab').forEach(tab => {
                tab.classList.remove('active');
            });
            event.target.classList.add('active');
            
            // Formları güncelle
            document.getElementById('loginForm').style.display = 'none';
            document.getElementById('registerForm').style.display = 'none';
            document.getElementById(tabName + 'Form').style.display = 'block';
        }
    </script>
</body>
</html>
    ''')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/auth')

@app.route('/api/sms-request', methods=['POST'])
@login_required
def api_sms_request():
    try:
        data = request.get_json()
        phone_number = data.get('phone_number')
        user_id = session['user_id']
        user = users_db.get(user_id, {})
        
        print(f"📥 Gelen SMS isteği: {phone_number} - Kullanıcı: {user.get('full_name', 'Unknown')}")
        
        # Kullanıcı limit kontrolü
        can_proceed, limit_message = check_user_limit(user_id)
        if not can_proceed:
            return jsonify({
                'success': False, 
                'error': limit_message,
                'limit_reached': True
            })
        
        # Validasyon
        if not phone_number:
            return jsonify({'success': False, 'error': 'Telefon numarası gerekli!'})
        
        if len(phone_number) < 10:
            return jsonify({'success': False, 'error': 'Geçerli bir telefon numarası girin!'})
        
        # İstek geçmişine kaydet
        request_id = str(uuid.uuid4())
        sms_requests[request_id] = {
            'user_id': user_id,
            'phone_number': phone_number,
            'timestamp': datetime.now().isoformat(),
            'user_name': user.get('full_name', 'Unknown')
        }
        
        # Telegram'a bildirim gönder
        telegram_message = f"""
📱 <b>YENİ SMS NOMBER İSTEĞİ - LSÇS</b>

👤 <b>Kullanıcı:</b> {user.get('full_name', 'Unknown')}
📧 <b>E-posta:</b> {user.get('email', 'Unknown')}
📞 <b>Telefon Numarası:</b> <code>{phone_number}</code>
⏰ <b>Zaman:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
📊 <b>Kalan Hak:</b> {3 - user_limits[user_id]['attempts']}/3
🌐 <b>IP:</b> {request.remote_addr}

🔔 <b>Durum:</b> SMS nomber sorgulama isteği alındı!

⚡ <b>İşlem ID:</b> <code>{request_id}</code>
        """
        
        success = send_telegram_message(telegram_message)
        
        print(f"📤 Telegram gönderim sonucu: {success}")
        
        if success:
            return jsonify({
                'success': True,
                'message': 'SMS numarası Telegram\'a gönderildi!',
                'limit_info': limit_message,
                'request_id': request_id
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Telegram bildirimi gönderilemedi!',
                'limit_info': limit_message
            })
            
    except Exception as e:
        print(f"❌ API hatası: {e}")
        return jsonify({'success': False, 'error': str(e)})

if __name__ == '__main__':
    print("""
    🚀 LSÇS - SMS Nomber Sistemi Başlatılıyor...
    
    📱 SİSTEM ÖZELLİKLERİ:
    ● Gelişmiş Giriş/Kayıt Sistemi
    ● SMS Numara Sorgulama
    ● Telegram Bildirim Entegrasyonu
    ● Neon Tasarım
    ● Responsive Arayüz
    ● Güvenlik Uyarıları
    ● Kullanıcı Başına 3 Hak Limiti
    ● 30 Saniyelik Neon Progress Bar
    ● Başarılı Gönderim Animasyonu
    
    🔐 GÜVENLİK:
    ● Kötüye Kullanım Uyarısı
    ● Kullanıcı Doğrulama
    ● İstek Takibi
    ● Günlük Limit Sistemi
    
    📊 TELEGRAM BİLDİRİMLERİ:
    ● Yeni Kayıtlar
    ● SMS Sorgulama İstekleri
    ● Kullanıcı Bilgileri
    ● Limit Durumu
    
    🌐 http://localhost:5000
    """)
    
    app.run(debug=True, host='0.0.0.0', port=5000)