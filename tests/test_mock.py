import pytest

MOCK_POSTS = [
    {"id": 1, "content": "Первый пост", "author": "Иван", "likes": 5, "comments": 2, "type": "post"},
    {"id": 2, "content": "Второй пост", "author": "Мария", "likes": 10, "comments": 4, "type": "news"},
    {"id": 3, "content": "Третий пост", "author": "Петр", "likes": 3, "comments": 1, "type": "post"}
]

MOCK_GROUPS = [
    {"id": 1, "name": "Клуб программирования", "description": "Для программистов", "members": 23},
    {"id": 2, "name": "Математический кружок", "description": "Олимпиадная математика", "members": 15}
]

MOCK_USERS = [
    {"id": 1, "username": "ivan", "full_name": "Иван Петров", "role": "admin"},
    {"id": 2, "username": "maria", "full_name": "Мария Смирнова", "role": "teacher"}
]


def filter_posts_by_type(posts, post_type):
    if post_type == 'all':
        return posts
    return [p for p in posts if p.get('type') == post_type]

def get_post_by_id(posts, post_id):
    return next((p for p in posts if p["id"] == post_id), None)

def get_group_by_id(groups, group_id):
    return next((g for g in groups if g["id"] == group_id), None)

def get_user_by_id(users, user_id):
    return next((u for u in users if u["id"] == user_id), None)

def create_post(posts, content, author):
    if not content or not content.strip():
        raise ValueError("Content cannot be empty")
    new_post = {
        "id": len(posts) + 1,
        "content": content,
        "author": author,
        "likes": 0,
        "comments": 0,
        "type": "post"
    }
    return new_post

def create_group(groups, name, description):
    if not name or not name.strip():
        raise ValueError("Group name cannot be empty")
    if not description or not description.strip():
        raise ValueError("Group description cannot be empty")
    new_group = {
        "id": len(groups) + 1,
        "name": name,
        "description": description,
        "members": 1
    }
    return new_group

def add_like(post):
    post["likes"] = post.get("likes", 0) + 1
    return post["likes"]

def remove_like(post):
    post["likes"] = max(0, post.get("likes", 0) - 1)
    return post["likes"]

def add_comment(post):
    post["comments"] = post.get("comments", 0) + 1
    return post["comments"]

def search_groups(groups, query):
    if not query:
        return groups
    q = query.lower()
    return [g for g in groups if q in g["name"].lower() or q in g["description"].lower()]

def search_users(users, query):
    if not query:
        return users
    q = query.lower()
    return [u for u in users if q in u["full_name"].lower() or q in u["username"].lower()]

class TestPosts:
    def test_filter_all_posts(self):
        result = filter_posts_by_type(MOCK_POSTS, 'all')
        assert len(result) == 3
    
    def test_filter_news_posts(self):
        result = filter_posts_by_type(MOCK_POSTS, 'news')
        assert len(result) == 1
        assert result[0]["type"] == "news"
    
    def test_filter_post_posts(self):
        result = filter_posts_by_type(MOCK_POSTS, 'post')
        assert len(result) == 2
    
    def test_get_post_by_id_found(self):
        post = get_post_by_id(MOCK_POSTS, 2)
        assert post is not None
        assert post["content"] == "Второй пост"
    
    def test_get_post_by_id_not_found(self):
        post = get_post_by_id(MOCK_POSTS, 999)
        assert post is None
    
    def test_create_post_success(self):
        new_post = create_post(MOCK_POSTS, "Новый пост", "Тестер")
        assert new_post["content"] == "Новый пост"
        assert new_post["likes"] == 0
    
    def test_create_post_empty_content(self):
        with pytest.raises(ValueError):
            create_post(MOCK_POSTS, "", "Тестер")
    
    def test_add_like(self):
        post = {"likes": 5}
        new_count = add_like(post)
        assert new_count == 6
    
    def test_remove_like(self):
        post = {"likes": 5}
        new_count = remove_like(post)
        assert new_count == 4
    
    def test_remove_like_from_zero(self):
        post = {"likes": 0}
        new_count = remove_like(post)
        assert new_count == 0
    
    def test_add_comment(self):
        post = {"comments": 3}
        new_count = add_comment(post)
        assert new_count == 4

class TestGroups:
    def test_get_group_by_id_found(self):
        group = get_group_by_id(MOCK_GROUPS, 1)
        assert group is not None
        assert group["name"] == "Клуб программирования"
    
    def test_get_group_by_id_not_found(self):
        group = get_group_by_id(MOCK_GROUPS, 999)
        assert group is None
    
    def test_create_group_success(self):
        new_group = create_group(MOCK_GROUPS, "Тестовая группа", "Описание")
        assert new_group["name"] == "Тестовая группа"
        assert new_group["members"] == 1
    
    def test_create_group_empty_name(self):
        with pytest.raises(ValueError):
            create_group(MOCK_GROUPS, "", "Описание")
    
    def test_create_group_empty_description(self):
        with pytest.raises(ValueError):
            create_group(MOCK_GROUPS, "Название", "")
    
    def test_search_groups_by_name(self):
        result = search_groups(MOCK_GROUPS, "программирования")
        assert len(result) == 1
        assert result[0]["name"] == "Клуб программирования"
    
    def test_search_groups_by_description(self):
        result = search_groups(MOCK_GROUPS, "олимпиадная")
        assert len(result) == 1
    
    def test_search_groups_empty_query(self):
        result = search_groups(MOCK_GROUPS, "")
        assert len(result) == 2

class TestUsers:
    def test_get_user_by_id_found(self):
        user = get_user_by_id(MOCK_USERS, 1)
        assert user is not None
        assert user["username"] == "ivan"
    
    def test_get_user_by_id_not_found(self):
        user = get_user_by_id(MOCK_USERS, 999)
        assert user is None
    
    def test_search_users_by_name(self):
        result = search_users(MOCK_USERS, "Иван")
        assert len(result) == 1
        assert result[0]["full_name"] == "Иван Петров"
    
    def test_search_users_by_username(self):
        result = search_users(MOCK_USERS, "maria")
        assert len(result) == 1
    
    def test_search_users_empty_query(self):
        result = search_users(MOCK_USERS, "")
        assert len(result) == 2

class TestIntegration:
    def test_full_post_flow(self):
        posts = MOCK_POSTS.copy()
        
        new_post = create_post(posts, "Интеграционный тест", "Тестер")
        posts.append(new_post)
        assert len(posts) == 4
        
        add_like(new_post)
        assert new_post["likes"] == 1
        
        add_comment(new_post)
        assert new_post["comments"] == 1
    
    def test_full_group_flow(self):
        groups = MOCK_GROUPS.copy()
        
        new_group = create_group(groups, "Новая группа", "Описание")
        groups.append(new_group)
        assert len(groups) == 3
        
        found = search_groups(groups, "Новая")
        assert len(found) == 1
        assert found[0]["name"] == "Новая группа"