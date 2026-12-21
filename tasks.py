from invoke import task

SRC = "src/sabhaya_parivar"


@task
def runserver(c):
    c.run(f"cd {SRC} && python manage.py runserver", pty=True)


@task
def migrate(c):
    c.run(f"cd {SRC} && python manage.py migrate", pty=True)


@task
def makemigrations(c):
    c.run(f"cd {SRC} && python manage.py makemigrations", pty=True)


@task
def test(c):
    c.run("pytest", pty=True)


@task
def shell(c):
    c.run(f"cd {SRC} && python manage.py shell", pty=True)
