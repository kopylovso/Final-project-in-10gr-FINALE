import pytest
from datetime import datetime


def formatTime(date_str):
    if not date_str:
        return ''
    date = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
    now = datetime.now()
    diff = (now - date).total_seconds()
    if diff < 60:
        return 'только что'
    elif diff < 3600:
        return f'{int(diff // 60)} мин назад'
    elif diff < 86400:
        return f'{int(diff // 3600)} ч назад'
    else:
        return date.strftime('%d.%m.%Y')

def getInitials(name):
    if not name:
        return '?'
    parts = name.split(' ')
    if len(parts) == 1:
        return parts[0][0].upper()
    return (parts[0][0] + parts[1][0]).upper()

def getAvatarColor(name):
    colors = ['#c0392b', '#2980b9', '#27ae60', '#8e44ad', '#d35400', '#16a085']
    if not name:
        return colors[0]
    hash_val = 0
    for c in name:
        hash_val = (hash_val * 31 + ord(c)) & 0xFFFFFFFF
    return colors[abs(hash_val) % len(colors)]

def escapeHtml(text):
    if not text:
        return ''
    return (text.replace('&', '&amp;')
                .replace('<', '&lt;')
                .replace('>', '&gt;')
                .replace('"', '&quot;')
                .replace("'", '&#39;'))

def validatePost(content):
    if not content or not content.strip():
        return False, "Напишите что-нибудь"
    if len(content) > 500:
        return False, "Пост не может быть длиннее 500 символов"
    return True, ""

def validateGroup(name, description):
    if not name or not name.strip():
        return False, "Введите название группы"
    if len(name) > 100:
        return False, "Название не может быть длиннее 100 символов"
    if not description or not description.strip():
        return False, "Введите описание группы"
    return True, ""

def filterPostsByType(posts, activeTab):
    if activeTab == 'all':
        return posts
    return [p for p in posts if p.get('type') == activeTab]

def paginate(items, page, perPage):
    start = (page - 1) * perPage
    return items[start:start + perPage]

def toggleLike(post):
    post['liked_by_me'] = not post.get('liked_by_me', False)
    if post['liked_by_me']:
        post['likes_count'] = post.get('likes_count', 0) + 1
    else:
        post['likes_count'] = max(0, post.get('likes_count', 0) - 1)
    return post['likes_count']

def searchGroups(groups, query):
    if not query:
        return groups
    q = query.lower()
    return [g for g in groups if q in g.get('name', '').lower() or q in g.get('description', '').lower()]

def searchUsers(users, query):
    if not query:
        return users
    q = query.lower()
    return [u for u in users if q in u.get('full_name', '').lower() or q in u.get('username', '').lower()]


class TestFormatTime:
    def test_just_now(self):
        now = datetime.now().isoformat()
        assert formatTime(now) == 'только что'
    
    def test_minutes_ago(self):
        from datetime import timedelta
        past = (datetime.now() - timedelta(minutes=5)).isoformat()
        result = formatTime(past)
        assert 'мин' in result
    
    def test_hours_ago(self):
        from datetime import timedelta
        past = (datetime.now() - timedelta(hours=2)).isoformat()
        result = formatTime(past)
        assert 'ч' in result
    
    def test_empty(self):
        assert formatTime('') == ''

class TestGetInitials:
    def test_two_words(self):
        assert getInitials('Иван Петров') == 'ИП'
    
    def test_one_word(self):
        assert getInitials('Иван') == 'И'
    
    def test_empty(self):
        assert getInitials('') == '?'

class TestGetAvatarColor:
    def test_returns_hex_color(self):
        color = getAvatarColor('Иван Петров')
        assert color.startswith('#')
        assert len(color) == 7
    
    def test_consistent(self):
        color1 = getAvatarColor('Тест')
        color2 = getAvatarColor('Тест')
        assert color1 == color2
    
    def test_empty_name(self):
        color = getAvatarColor('')
        assert color.startswith('#')

class TestEscapeHtml:
    def test_escapes_script_tags(self):
        result = escapeHtml('<script>alert("xss")</script>')
        assert '&lt;' in result
        assert '&gt;' in result
    
    def test_escapes_quotes(self):
        result = escapeHtml('test "quote"')
        assert '&quot;' in result
    
    def test_empty(self):
        assert escapeHtml('') == ''

class TestValidatePost:
    def test_valid_post(self):
        valid, msg = validatePost('Нормальный пост')
        assert valid is True
        assert msg == ''
    
    def test_empty_post(self):
        valid, msg = validatePost('')
        assert valid is False
        assert 'Напишите' in msg
    
    def test_too_long_post(self):
        long_text = 'a' * 501
        valid, msg = validatePost(long_text)
        assert valid is False
        assert '500' in msg

class TestValidateGroup:
    def test_valid_group(self):
        valid, msg = validateGroup('Название', 'Описание')
        assert valid is True
    
    def test_empty_name(self):
        valid, msg = validateGroup('', 'Описание')
        assert valid is False
        assert 'название' in msg.lower()
    
    def test_empty_description(self):
        valid, msg = validateGroup('Название', '')
        assert valid is False
        assert 'описание' in msg.lower()
    
    def test_name_too_long(self):
        long_name = 'a' * 101
        valid, msg = validateGroup(long_name, 'Описание')
        assert valid is False
        assert '100' in msg

class TestFilterPostsByType:
    def test_all_tab(self):
        posts = [{'type': 'news'}, {'type': 'post'}, {'type': 'news'}]
        result = filterPostsByType(posts, 'all')
        assert len(result) == 3
    
    def test_news_tab(self):
        posts = [{'type': 'news'}, {'type': 'post'}, {'type': 'news'}]
        result = filterPostsByType(posts, 'news')
        assert len(result) == 2
    
    def test_post_tab(self):
        posts = [{'type': 'news'}, {'type': 'post'}, {'type': 'news'}]
        result = filterPostsByType(posts, 'post')
        assert len(result) == 1

class TestPaginate:
    def test_first_page(self):
        items = list(range(1, 26))
        result = paginate(items, 1, 10)
        assert len(result) == 10
        assert result[0] == 1
    
    def test_second_page(self):
        items = list(range(1, 26))
        result = paginate(items, 2, 10)
        assert len(result) == 10
        assert result[0] == 11
    
    def test_last_page(self):
        items = list(range(1, 26))
        result = paginate(items, 3, 10)
        assert len(result) == 5

class TestToggleLike:
    def test_like_post(self):
        post = {'liked_by_me': False, 'likes_count': 5}
        new_count = toggleLike(post)
        assert post['liked_by_me'] is True
        assert post['likes_count'] == 6
        assert new_count == 6
    
    def test_unlike_post(self):
        post = {'liked_by_me': True, 'likes_count': 5}
        new_count = toggleLike(post)
        assert post['liked_by_me'] is False
        assert post['likes_count'] == 4

class TestSearchGroups:
    def test_search_by_name(self):
        groups = [
            {'name': 'Python Club', 'description': 'Programming'},
            {'name': 'Math Club', 'description': 'Math'}
        ]
        result = searchGroups(groups, 'Python')
        assert len(result) == 1
        assert result[0]['name'] == 'Python Club'
    
    def test_search_by_description(self):
        groups = [
            {'name': 'Club1', 'description': 'Python programming'},
            {'name': 'Club2', 'description': 'Math'}
        ]
        result = searchGroups(groups, 'programming')
        assert len(result) == 1
    
    def test_empty_query(self):
        groups = [{'name': 'Test', 'description': 'Desc'}]
        result = searchGroups(groups, '')
        assert len(result) == 1

class TestSearchUsers:
    def test_search_by_full_name(self):
        users = [
            {'full_name': 'Иван Петров', 'username': 'ivan'},
            {'full_name': 'Мария Смирнова', 'username': 'maria'}
        ]
        result = searchUsers(users, 'Иван')
        assert len(result) == 1
    
    def test_search_by_username(self):
        users = [
            {'full_name': 'Иван Петров', 'username': 'ivan'},
            {'full_name': 'Мария Смирнова', 'username': 'maria'}
        ]
        result = searchUsers(users, 'maria')
        assert len(result) == 1