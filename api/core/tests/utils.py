def login_client(client , user_email):
    client.post(
        "/token/login-any-user/",
        json={"email" : user_email}
    )
    return client