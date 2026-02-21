"""
Management command to seed the database with sample data.
Usage: python manage.py seed_data
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from content.models import Category, Tag, Course, Module, Lesson, Roadmap, RoadmapStep
from practice.models import Question, MCQOption, Test
from payments.models import Plan
from interviews.models import Mentor, InterviewSlot
from datetime import date, time, timedelta
from django.utils import timezone
from django.utils.text import slugify

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed database with sample data for development'

    def handle(self, *args, **options):
        self.stdout.write('🌱 Seeding database...\n')

        # Create admin user
        admin, created = User.objects.get_or_create(
            email='admin@devevate.com',
            defaults={
                'username': 'admin',
                'is_staff': True,
                'is_superuser': True,
                'first_name': 'Admin',
                'last_name': 'User',
            }
        )
        if created:
            admin.set_password('admin123')
            admin.save()
            self.stdout.write(self.style.SUCCESS('✅ Admin user created (admin@devevate.com / admin123)'))

        # Create test users
        users = []
        for i in range(1, 6):
            user, created = User.objects.get_or_create(
                email=f'dev{i}@test.com',
                defaults={
                    'username': f'developer{i}',
                    'first_name': f'Dev',
                    'last_name': f'User{i}',
                }
            )
            if created:
                user.set_password('test123')
                user.save()
            users.append(user)
        self.stdout.write(self.style.SUCCESS('✅ Test users created'))

        # Create Tags
        tag_data = [
            ('Python', '#3776AB'), ('JavaScript', '#F7DF1E'), ('React', '#61DAFB'),
            ('Django', '#092E20'), ('SQL', '#336791'), ('DSA', '#FF6B6B'),
            ('System Design', '#4ECDC4'), ('REST API', '#FF8C00'),
            ('Docker', '#2496ED'), ('AWS', '#FF9900'), ('Git', '#F05032'),
            ('Node.js', '#339933'), ('TypeScript', '#3178C6'), ('MongoDB', '#47A248'),
        ]
        tags = {}
        for name, color in tag_data:
            tag, _ = Tag.objects.get_or_create(
                name=name,
                defaults={'slug': slugify(name), 'color': color}
            )
            tags[name] = tag
        self.stdout.write(self.style.SUCCESS('✅ Tags created'))

        # Create Categories
        category_data = [
            ('Data Structures & Algorithms', 'dsa', 'Master DSA for coding interviews', 'code', 1),
            ('System Design', 'system-design', 'Design scalable systems', 'architecture', 2),
            ('Web Development', 'web-dev', 'Full stack web development', 'globe', 3),
            ('Database & SQL', 'database', 'Master databases and query optimization', 'database', 4),
            ('DevOps & Cloud', 'devops', 'CI/CD, Docker, Kubernetes, AWS', 'cloud', 5),
            ('Behavioral Interview', 'behavioral', 'Ace behavioral interviews', 'users', 6),
        ]
        categories = {}
        for name, slug, desc, icon, order in category_data:
            cat, _ = Category.objects.get_or_create(
                slug=slug,
                defaults={'name': name, 'description': desc, 'icon': icon, 'order': order}
            )
            categories[slug] = cat
        self.stdout.write(self.style.SUCCESS('✅ Categories created'))

        # Create Courses
        courses_data = [
            {
                'title': 'DSA Masterclass - From Zero to Hero',
                'slug': 'dsa-masterclass',
                'short_description': 'Complete Data Structures & Algorithms course for interview preparation.',
                'description': 'Learn Arrays, Linked Lists, Trees, Graphs, Dynamic Programming and more with 200+ problems.',
                'category': 'dsa',
                'difficulty': 'beginner',
                'estimated_hours': 60,
                'tags': ['Python', 'DSA'],
                'modules': [
                    ('Arrays & Strings', [
                        ('Two Pointer Technique', 'article', 30),
                        ('Sliding Window Pattern', 'article', 25),
                        ('Array Manipulation Problems', 'exercise', 45),
                    ]),
                    ('Linked Lists', [
                        ('Singly Linked List Basics', 'video', 20),
                        ('Reverse a Linked List', 'article', 15),
                        ('Linked List Practice', 'exercise', 40),
                    ]),
                    ('Trees & Graphs', [
                        ('Binary Tree Traversals', 'video', 30),
                        ('BST Operations', 'article', 25),
                        ('Graph BFS & DFS', 'article', 35),
                    ]),
                ]
            },
            {
                'title': 'System Design Interview Prep',
                'slug': 'system-design-prep',
                'short_description': 'Learn to design scalable systems like URL Shortener, Twitter, Instagram.',
                'description': 'Comprehensive system design course covering load balancing, caching, database sharding, and real-world architecture.',
                'category': 'system-design',
                'difficulty': 'advanced',
                'estimated_hours': 40,
                'access_level': 'premium',
                'tags': ['System Design', 'AWS'],
                'modules': [
                    ('Fundamentals', [
                        ('CAP Theorem', 'article', 20),
                        ('Load Balancing', 'video', 25),
                        ('Caching Strategies', 'article', 30),
                    ]),
                    ('Real-world Designs', [
                        ('Design URL Shortener', 'article', 45),
                        ('Design Twitter', 'article', 60),
                        ('Design Instagram', 'article', 50),
                    ]),
                ]
            },
            {
                'title': 'Full Stack Django + React',
                'slug': 'fullstack-django-react',
                'short_description': 'Build production-ready apps with Django backend and React frontend.',
                'description': 'End-to-end full stack development with Django REST Framework and React, including authentication, deployment.',
                'category': 'web-dev',
                'difficulty': 'intermediate',
                'estimated_hours': 50,
                'tags': ['Django', 'React', 'Python', 'JavaScript', 'REST API'],
                'modules': [
                    ('Django Fundamentals', [
                        ('Models & ORM', 'video', 30),
                        ('Django REST Framework', 'article', 40),
                        ('Authentication with JWT', 'article', 25),
                    ]),
                    ('React Fundamentals', [
                        ('Components & State', 'video', 30),
                        ('React Router', 'article', 20),
                        ('API Integration', 'exercise', 35),
                    ]),
                ]
            },
        ]

        for course_data in courses_data:
            modules_data = course_data.pop('modules')
            course_tags = course_data.pop('tags')
            cat_slug = course_data.pop('category')
            access_level = course_data.pop('access_level', 'free')

            course, created = Course.objects.get_or_create(
                slug=course_data['slug'],
                defaults={
                    **course_data,
                    'category': categories[cat_slug],
                    'author': admin,
                    'access_level': access_level,
                    'is_published': True,
                }
            )

            if created:
                for tag_name in course_tags:
                    if tag_name in tags:
                        course.tags.add(tags[tag_name])

                for order, (mod_title, lessons) in enumerate(modules_data):
                    module = Module.objects.create(
                        course=course,
                        title=mod_title,
                        order=order,
                    )
                    for les_order, (les_title, content_type, duration) in enumerate(lessons):
                        Lesson.objects.create(
                            module=module,
                            title=les_title,
                            content_type=content_type,
                            content=f'## {les_title}\n\nDetailed content for this lesson coming soon...',
                            duration_minutes=duration,
                            order=les_order,
                        )

        self.stdout.write(self.style.SUCCESS('✅ Courses with modules & lessons created'))

        # Create MCQ Questions
        mcq_data = [
            {
                'title': 'What is the time complexity of binary search?',
                'difficulty': 'easy',
                'description': 'Given a sorted array, what is the time complexity of binary search?',
                'explanation': 'Binary search divides the search space in half each iteration, giving O(log n) time complexity.',
                'company_tags': ['Google', 'Amazon', 'Microsoft'],
                'options': [
                    ('O(n)', False),
                    ('O(log n)', True),
                    ('O(n log n)', False),
                    ('O(1)', False),
                ],
            },
            {
                'title': 'Which data structure uses LIFO?',
                'difficulty': 'easy',
                'description': 'Which of the following data structures follows the Last In, First Out (LIFO) principle?',
                'explanation': 'A Stack follows LIFO - the last element pushed is the first to be popped.',
                'company_tags': ['TCS', 'Infosys', 'Wipro'],
                'options': [
                    ('Queue', False),
                    ('Stack', True),
                    ('Linked List', False),
                    ('Tree', False),
                ],
            },
            {
                'title': 'What is Django ORM?',
                'difficulty': 'medium',
                'description': 'Which statement best describes Django ORM?',
                'explanation': 'Django ORM (Object-Relational Mapping) provides a Pythonic way to interact with databases without writing raw SQL.',
                'company_tags': ['Zomato', 'Swiggy', 'Razorpay'],
                'options': [
                    ('A JavaScript framework', False),
                    ('A tool to map Python objects to database tables', True),
                    ('A CSS preprocessor', False),
                    ('A testing library', False),
                ],
            },
            {
                'title': 'Explain the CAP theorem',
                'difficulty': 'hard',
                'description': 'In the CAP theorem, a distributed system can guarantee at most how many of the three properties simultaneously?',
                'explanation': 'The CAP theorem states that a distributed system can provide at most 2 of 3 guarantees: Consistency, Availability, and Partition tolerance.',
                'company_tags': ['Google', 'Meta', 'Netflix'],
                'options': [
                    ('1', False),
                    ('2', True),
                    ('3', False),
                    ('None', False),
                ],
            },
        ]

        for q_data in mcq_data:
            options = q_data.pop('options')
            slug = slugify(q_data['title'])[:50]
            question, created = Question.objects.get_or_create(
                slug=slug,
                defaults={
                    **q_data,
                    'question_type': 'mcq',
                    'author': admin,
                    'is_published': True,
                    'points': 10 if q_data['difficulty'] == 'easy' else 20 if q_data['difficulty'] == 'medium' else 30,
                }
            )
            if created:
                question.tags.add(tags['DSA'])
                for order, (text, is_correct) in enumerate(options):
                    MCQOption.objects.create(
                        question=question,
                        text=text,
                        is_correct=is_correct,
                        order=order,
                    )

        self.stdout.write(self.style.SUCCESS('✅ Practice questions created'))

        # Create a Test
        test, created = Test.objects.get_or_create(
            slug='dsa-basics-test',
            defaults={
                'title': 'DSA Basics Assessment',
                'description': 'Test your fundamentals of Data Structures & Algorithms',
                'test_type': 'practice',
                'duration_minutes': 30,
                'total_marks': 100,
                'passing_marks': 60,
                'is_published': True,
            }
        )
        if created:
            test.questions.set(Question.objects.filter(is_published=True)[:4])
        self.stdout.write(self.style.SUCCESS('✅ Practice test created'))

        # Create Roadmap
        roadmap, created = Roadmap.objects.get_or_create(
            slug='fullstack-developer-2024',
            defaults={
                'title': 'Full Stack Developer Roadmap 2024',
                'description': 'Complete roadmap to become a full stack developer in 12 weeks.',
                'difficulty': 'beginner',
                'estimated_weeks': 12,
                'is_published': True,
            }
        )
        if created:
            steps = [
                ('Learn HTML, CSS & JavaScript', 1, 1),
                ('Master Python / JavaScript', 2, 2),
                ('Learn Django / Node.js', 3, 3),
                ('Database Design & SQL', 4, 4),
                ('REST API Development', 5, 5),
                ('React Fundamentals', 6, 6),
                ('State Management & Routing', 7, 7),
                ('Authentication & Authorization', 8, 8),
                ('Testing & Debugging', 9, 9),
                ('Docker & Deployment', 10, 10),
                ('System Design Basics', 11, 11),
                ('Build Portfolio Projects', 12, 12),
            ]
            for title, order, week in steps:
                RoadmapStep.objects.create(
                    roadmap=roadmap,
                    title=title,
                    description=f'Week {week}: {title}',
                    order=order,
                    week_number=week,
                )
        self.stdout.write(self.style.SUCCESS('✅ Roadmap created'))

        # Create Subscription Plans
        plans_data = [
            ('Starter', 'starter', '₹299/month - Basic access', 299, 'monthly', 
             ['MCQ Practice', 'Basic Roadmaps', '50 Questions/month']),
            ('Pro', 'pro', '₹599/month - Full access', 599, 'monthly',
             ['Unlimited Questions', 'All Courses', 'Mock Tests', 'Company-wise Prep']),
            ('Elite', 'elite', '₹999/month - Premium everything', 999, 'monthly',
             ['Everything in Pro', 'Mock Interviews', 'Resume Review', 'Priority Support', '1-on-1 Mentoring']),
        ]
        for name, slug, desc, price, duration, features in plans_data:
            Plan.objects.get_or_create(
                slug=slug,
                defaults={
                    'name': name, 'description': desc, 'price': price,
                    'duration': duration, 'features': features,
                }
            )
        self.stdout.write(self.style.SUCCESS('✅ Subscription plans created'))

        # Create Mentor
        mentor_user, created = User.objects.get_or_create(
            email='mentor@devevate.com',
            defaults={
                'username': 'mentor_rahul',
                'first_name': 'Rahul',
                'last_name': 'Sharma',
            }
        )
        if created:
            mentor_user.set_password('mentor123')
            mentor_user.save()

        mentor, created = Mentor.objects.get_or_create(
            user=mentor_user,
            defaults={
                'title': 'Senior SDE @ Amazon',
                'company': 'Amazon',
                'years_experience': 8,
                'bio': 'Experienced SDE with 8+ years at Amazon. Conducted 200+ interviews. Passionate about helping developers crack their dream jobs.',
                'specializations': ['DSA', 'System Design', 'Backend'],
                'hourly_rate': 500,
            }
        )

        # Create interview slots for next 7 days
        if created:
            for day in range(1, 8):
                slot_date = date.today() + timedelta(days=day)
                for hour in [10, 14, 18]:
                    InterviewSlot.objects.get_or_create(
                        mentor=mentor,
                        date=slot_date,
                        start_time=time(hour, 0),
                        defaults={'end_time': time(hour + 1, 0)},
                    )
        self.stdout.write(self.style.SUCCESS('✅ Mentor & interview slots created'))

        self.stdout.write(self.style.SUCCESS('\n🎉 Database seeding complete!'))
        self.stdout.write(self.style.WARNING(
            '\n📋 Login Credentials:\n'
            '   Admin: admin@devevate.com / admin123\n'
            '   Mentor: mentor@devevate.com / mentor123\n'
            '   Test Users: dev1@test.com to dev5@test.com / test123\n'
        ))
