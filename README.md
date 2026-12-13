# csb-course-project

this app is build using django polls app tutorial

https://docs.djangoproject.com/en/3.1/intro/tutorial01/

in mysite/

## run migrations:

python manage.py migrate

## start app:

python manage.py runserver

Pussikalja App
pages available
- /polls
  
- /admin
  
- /polls/questionid
  
- /polls/questionid/results
  
- polls/questionid/admin-results

  ## Flaws
  ### (1) Broken Access Control
  /admin-results can be accesed without login or without admin account
  ### (2) Cryptographic Failures
  App saves passwords using unsafe encryption (md5)
  ### (3) Injection
  Search bar in /polls 
  ### (4) Identification and Authentication Failures
  No passwords validation when creating a new user
  ### (5) Security Logging and Monitoring Failures.
  Brute force can be used for logging in
