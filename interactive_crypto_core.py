#!/usr/bin/env python3
"""
القلب الأساسي لأداة التشفير
"""

import os
import base64
import hashlib
import argparse
import getpass
from pathlib import Path
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
import zipfile
import tempfile

class AdvancedFileCrypto:
    def __init__(self):
        self.version = "2.0"
        self.author = "[اسمك]"
        
    def generate_key(self, password: str, salt: bytes = None) -> tuple:
        """إنشاء مفتاح قوي من كلمة المرور"""
        if salt is None:
            salt = os.urandom(32)
        
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA512(),
            length=32,
            salt=salt,
            iterations=100000,
            backend=default_backend()
        )
        key = kdf.derive(password.encode('utf-8'))
        return key, salt
    
    def encrypt_file(self, input_file: str, output_file: str, password: str) -> dict:
        """تشفير ملف فردي"""
        try:
            with open(input_file, 'rb') as f:
                file_data = f.read()
            
            key, salt = self.generate_key(password)
            iv = os.urandom(16)
            
            cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
            encryptor = cipher.encryptor()
            
            pad_length = 16 - (len(file_data) % 16)
            file_data += bytes([pad_length]) * pad_length
            
            encrypted_data = encryptor.update(file_data) + encryptor.finalize()
            
            with open(output_file, 'wb') as f:
                f.write(salt)
                f.write(iv)
                f.write(encrypted_data)
            
            return {
                'status': 'success',
                'input_file': input_file,
                'output_file': output_file,
                'file_size': len(file_data),
                'salt': base64.b64encode(salt).decode(),
                'algorithm': 'AES-256-CBC'
            }
            
        except Exception as e:
            return {'status': 'error', 'message': str(e)}
    
    def decrypt_file(self, input_file: str, output_file: str, password: str) -> dict:
        """فك تشفير ملف فردي"""
        try:
            with open(input_file, 'rb') as f:
                salt = f.read(32)
                iv = f.read(16)
                encrypted_data = f.read()
            
            key, _ = self.generate_key(password, salt)
            
            cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
            decryptor = cipher.decryptor()
            
            decrypted_data = decryptor.update(encrypted_data) + decryptor.finalize()
            
            pad_length = decrypted_data[-1]
            decrypted_data = decrypted_data[:-pad_length]
            
            with open(output_file, 'wb') as f:
                f.write(decrypted_data)
            
            return {
                'status': 'success',
                'input_file': input_file,
                'output_file': output_file,
                'file_size': len(decrypted_data)
            }
            
        except Exception as e:
            return {'status': 'error', 'message': str(e)}
    
    def encrypt_folder(self, folder_path: str, output_path: str, password: str) -> dict:
        """تشفير مجلد كامل"""
        try:
            folder_path = Path(folder_path)
            
            temp_zip = tempfile.NamedTemporaryFile(suffix='.zip', delete=False)
            
            with zipfile.ZipFile(temp_zip.name, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for file_path in folder_path.rglob('*'):
                    if file_path.is_file():
                        arcname = file_path.relative_to(folder_path)
                        zipf.write(file_path, arcname)
            
            result = self.encrypt_file(temp_zip.name, output_path, password)
            os.unlink(temp_zip.name)
            
            if result['status'] == 'success':
                result['folder'] = str(folder_path)
                result['files_encrypted'] = len(list(folder_path.rglob('*')))
            
            return result
            
        except Exception as e:
            return {'status': 'error', 'message': str(e)}
    
    def decrypt_folder(self, input_file: str, output_folder: str, password: str) -> dict:
        """فك تشفير مجلد"""
        try:
            temp_zip = tempfile.NamedTemporaryFile(suffix='.zip', delete=False)
            
            self.decrypt_file(input_file, temp_zip.name, password)
            
            with zipfile.ZipFile(temp_zip.name, 'r') as zipf:
                zipf.extractall(output_folder)
            
            os.unlink(temp_zip.name)
            
            return {
                'status': 'success',
                'input_file': input_file,
                'output_folder': output_folder,
                'files_decrypted': len(list(Path(output_folder).rglob('*')))
            }
            
        except Exception as e:
            return {'status': 'error', 'message': str(e)}
    
    def generate_checksum(self, file_path: str, algorithm: str = 'sha256') -> str:
        """إنشاء checksum للملف"""
        hash_func = getattr(hashlib, algorithm)()
        
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_func.update(chunk)
        
        return hash_func.hexdigest()
    
    def secure_delete(self, file_path: str, passes: int = 3) -> bool:
        """حذف آمن للملف"""
        try:
            file_path = Path(file_path)
            if not file_path.exists():
                return False
            
            file_size = file_path.stat().st_size
            
            for _ in range(passes):
                with open(file_path, 'wb') as f:
                    f.write(os.urandom(file_size))
            
            file_path.unlink()
            return True
            
        except Exception as e:
            print(f"خطأ في الحذف الآمن: {e}")
            return False

class CryptoCLI:
    def __init__(self):
        self.crypto = AdvancedFileCrypto()
        
    def display_banner(self):
        """عرض شاشة الترحيب"""
        banner = f"""
╔═══════════════════════════════════════════════╗
║          أداة تشفير الملفات المتقدمة          ║
║                 الإصدار {self.crypto.version}                 ║
║        المطور: {self.crypto.author}        ║
╚═══════════════════════════════════════════════╝
        """
        print(banner)
    
    def get_password(self, confirm: bool = False) -> str:
        """الحصول على كلمة مرور من المستخدم"""
        while True:
            password = getpass.getpass("🔑 أدخل كلمة المرور: ")
            if not password:
                print("❌ كلمة المرور مطلوبة!")
                continue
                
            if confirm:
                confirm_password = getpass.getpass("🔑 أكد كلمة المرور: ")
                if password != confirm_password:
                    print("❌ كلمات المرور غير متطابقة!")
                    continue
            
            if len(password) < 8:
                print("⚠️  كلمة المرور يجب أن تكون 8 أحرف على الأقل")
                continue
                
            return password

if __name__ == "__main__":
    from interactive_crypto import InteractiveCrypto
    app = InteractiveCrypto()
    app.main_menu()