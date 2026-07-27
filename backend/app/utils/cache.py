"""
Redis Cache Mekanizması
"""
from functools import wraps
from typing import Any, Callable, Optional
import hashlib
import json
import inspect
from redis import Redis
from app.config import settings

# Redis bağlantısı
try:
    redis_client = Redis.from_url(settings.REDIS_URL, decode_responses=True)
    redis_client.ping()
    print("✅ Redis bağlantısı başarılı")
except Exception as e:
    redis_client = None
    print(f"⚠️ Redis bağlanamadı: {e}")

def get_cache_key(func_name: str, args: tuple, kwargs: dict, ignore_args: list = None) -> str:
    """Fonksiyon argümanlarından cache key oluştur"""
    if ignore_args is None:
        ignore_args = ['db', 'session']
    
    # Session objelerini filtrele
    filtered_args = []
    for arg in args:
        if hasattr(arg, '__class__') and 'Session' in str(arg.__class__):
            continue
        if hasattr(arg, '__class__') and 'Query' in str(arg.__class__):
            continue
        filtered_args.append(arg)
    
    filtered_kwargs = {}
    for key, value in kwargs.items():
        if key in ignore_args:
            continue
        if hasattr(value, '__class__') and 'Session' in str(value.__class__):
            continue
        if hasattr(value, '__class__') and 'Query' in str(value.__class__):
            continue
        filtered_kwargs[key] = value
    
    hash_input = {
        'func': func_name,
        'args': filtered_args,
        'kwargs': filtered_kwargs
    }
    
    try:
        hash_str = json.dumps(hash_input, default=str, sort_keys=True)
        return hashlib.md5(hash_str.encode()).hexdigest()[:16]
    except:
        return hashlib.md5(f"{func_name}_{len(args)}_{len(kwargs)}".encode()).hexdigest()[:16]

def cache(
    key_prefix: str,
    expire: int = 300,
    ignore_args: Optional[list] = None
):
    """Redis cache decorator"""
    if ignore_args is None:
        ignore_args = ['db', 'session']
    
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            if redis_client is None:
                return func(*args, **kwargs)
            
            cache_key = f"{key_prefix}_{get_cache_key(func.__name__, args, kwargs, ignore_args)}"
            
            try:
                cached_data = redis_client.get(cache_key)
                if cached_data:
                    return json.loads(cached_data)
            except Exception as e:
                print(f"⚠️ Cache okuma hatası: {e}")
            
            result = func(*args, **kwargs)
            
            try:
                if result is not None:
                    redis_client.setex(cache_key, expire, json.dumps(result, default=str))
            except Exception as e:
                print(f"⚠️ Cache yazma hatası: {e}")
            
            return result
        
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            if redis_client is None:
                return await func(*args, **kwargs)
            
            cache_key = f"{key_prefix}_{get_cache_key(func.__name__, args, kwargs, ignore_args)}"
            
            try:
                cached_data = redis_client.get(cache_key)
                if cached_data:
                    return json.loads(cached_data)
            except Exception as e:
                print(f"⚠️ Cache okuma hatası: {e}")
            
            result = await func(*args, **kwargs)
            
            try:
                if result is not None:
                    redis_client.setex(cache_key, expire, json.dumps(result, default=str))
            except Exception as e:
                print(f"⚠️ Cache yazma hatası: {e}")
            
            return result
        
        if inspect.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper
    
    return decorator

def invalidate_cache(pattern: str):
    """Cache'i temizle - DİKKAT: DICT DÖNDÜRMEZ"""
    if redis_client is None:
        return
    
    try:
        keys = redis_client.keys(pattern)
        if keys:
            redis_client.delete(*keys)
            print(f"✅ Cache temizlendi: {len(keys)} anahtar")
    except Exception as e:
        print(f"⚠️ Cache temizleme hatası: {e}")
