System Analysis and Requirements Gathering Document
1. Introduction
1.1 Purpose
This document outlines the system analysis and requirements for the Car Detailing System, a web-based platform designed to facilitate car detailing services by connecting customers with dealers. The system supports booking management, payment processing (via Stripe for app bookings and virtual cards for cash payments), dealer verification, promotions, and webhook integration for dealers with external websites. It aims to streamline operations, ensure secure transactions, and provide an efficient user experience for customers, dealers, and administrators.
1.2 Scope
The Car Detailing System is a Django-based web application with a RESTful API, built using Django Rest Framework (DRF). It includes:

User management (customers, dealers, admins) with role-based access.
Vehicle and service management, including scheduling and availability.
Booking system with support for app-based and external (dealer website) bookings.
Payment processing for app bookings (Stripe) and cash payments (virtual cards).
Promotion and commission management with per-dealer commission rates.
Webhook integration for real-time updates to external dealer systems.
Notifications, reviews, and dealer verification processes.
Admin interface for managing all system components, built with Django Unfold.

The system supports both development and production environments, with secure configurations for production (e.g., SSL, CORS, logging).
1.3 Stakeholders

Customers: End-users who book car detailing services through the app.
Dealers: Service providers who offer detailing services, manage bookings, and may have external websites.
Administrators: System managers who oversee user management, dealer verification, payments, and system configurations.
Developers: Maintain and extend the system, ensuring scalability and security.

2. System Analysis
2.1 Current System
The current system is a Django application with a modular structure, including:

Models: Defined in cardealing/models.py, covering user profiles (CustomerProfile, DealerProfile), vehicles, services (ServiceCategory, Service, ServiceAvailability, ServiceSlot), bookings, payments (Payment, PayoutRequest, VirtualCard, BalanceTransaction), promotions, webhooks (WebhookConfiguration, WebhookEvent, WebhookLog), notifications, reviews, dealer verification (DealerVerificationDocument), and commission history (CommissionHistory).
Admin Interface: Configured in cardealing/admin.py using Django Unfold, providing a user-friendly interface for managing all models, with custom permissions and inlines (e.g., DealerVerificationDocumentInline).
API: Implemented in the api/ folder (serializers.py, views.py, urls.py, permissions.py), using DRF with JWT authentication and role-based permissions (IsAdmin, IsDealer, IsCustomer, IsOwnerOrAdmin).
Settings: Split into base.py (core settings), dev.py (development with debug tools), and prod.py (production with secure configurations).
Unfold Configuration: Defined in unfold_admin.py, customizing the admin panel's appearance and navigation.

The system supports external bookings (no payment records in the app), variable commission rates per dealer, and cash payment processing via virtual cards.
2.2 Problem Statement
The car detailing industry requires an efficient platform to:

Connect customers with verified dealers for booking services.
Support dealers with external websites through webhook integration.
Handle payments securely, including app-based (Stripe) and cash payments (virtual cards).
Provide flexible commission structures and promotion management.
Ensure secure, scalable, and maintainable operations with role-based access control.

Current challenges include:

Lack of a centralized API for external integrations.
Need for robust permission management to restrict access based on user roles.
Requirement for detailed financial tracking (e.g., commission history, balance transactions).
Need for promotion and service availability features to enhance user engagement.

2.3 System Objectives

Provide a scalable RESTful API for managing all system entities (users, vehicles, services, bookings, etc.).
Implement role-based authentication and permissions to ensure secure access.
Support external dealer websites via webhooks for real-time synchronization.
Enable flexible commission rates and promotion application for bookings.
Offer a user-friendly admin interface for system management.
Ensure secure payment processing and financial auditing.
Support development and production environments with appropriate configurations.

3. Requirements
3.1 Functional Requirements
User Management

FR1: Register and manage customer profiles with details (e.g., date of birth, address, notification preferences).
FR2: Register and manage dealer profiles with business details, bank information, and commission rates.
FR3: Automatically create CustomerProfile or DealerProfile upon user registration based on UserProfile.user_type.
FR4: Allow admins to verify dealers through document submission (DealerVerificationDocument).

Vehicle Management

FR5: Customers can add and manage vehicles (make, model, year, license plate, etc.).
FR6: Restrict vehicle access to owners or admins.

Service Management

FR7: Dealers can create and manage service categories, services, and service slots.
FR8: Support service availability by location and time (ServiceAvailability).
FR9: Sync services and slots with external dealer websites using external_service_id and external_slot_id.

Booking Management

FR10: Customers can book services with dealers, specifying vehicles and optional promotions.
FR11: Support bookings from the app (source='app') and external websites (source='external').
FR12: Calculate platform commissions and dealer amounts based on DealerProfile.commission_percentage for app bookings; set commission to 0 for external bookings.
FR13: Allow dealers to accept, reject, or cancel bookings, with deadlines (dealer_response_deadline).

Payment Management

FR14: Process app-based payments via Stripe, storing transaction_id and gateway_response.
FR15: Support cash payments via dealer virtual cards (VirtualCard), linking to Payment records.
FR16: Allow dealers to request payouts (PayoutRequest) with bank details.
FR17: Track all balance changes (BalanceTransaction) for auditing.

Promotion Management

FR18: Admins can create and manage promotions with discount percentages or amounts.
FR19: Apply promotions to bookings, adjusting total_amount before commission calculations.

Webhook Integration

FR20: Dealers can configure webhooks (WebhookConfiguration) for external websites to receive updates on bookings, services, and slots.
FR21: Log webhook events (WebhookEvent) and delivery attempts (WebhookLog) with retry logic.

Notifications and Reviews

FR22: Send notifications to users for booking updates, payment confirmations, etc.
FR23: Allow customers to submit reviews for dealers post-booking, updating dealer ratings.

API Requirements

FR24: Provide RESTful API endpoints for all models, secured with JWT authentication.
FR25: Restrict API access based on user roles (admin, dealer, customer) and ownership.

3.2 Non-Functional Requirements

NFR1: Ensure system availability of 99.9% in production.
NFR2: Secure all API endpoints with JWT authentication and role-based permissions.
NFR3: Optimize database queries with indexes for performance (e.g., on is_active, status fields).
NFR4: Support scalability for up to 10,000 users and 100,000 bookings.
NFR5: Ensure data privacy with secure storage of sensitive information (e.g., bank details, virtual card numbers).
NFR6: Provide a responsive admin interface using Django Unfold.
NFR7: Log all critical actions (e.g., payments, balance changes) for auditing.
NFR8: Support development and production environments with distinct configurations (e.g., debug tools in dev, SSL in prod).

3.3 Constraints

C1: Use Django and DRF for the backend to leverage existing infrastructure.
C2: Integrate with Stripe for payment processing.
C3: Support PostgreSQL (preferred) or SQLite (development fallback) for the database.
C4: Restrict admin access to superusers in the admin interface and API.
C5: Ensure compatibility with Django Unfold for the admin panel.
C6: Avoid local file I/O for API operations to ensure compatibility with cloud deployments.

4. System Architecture
4.1 System Components

Backend: Django with DRF, handling business logic, database interactions, and API endpoints.
Database: PostgreSQL (production) or SQLite (development), storing all models (CustomerProfile, Booking, etc.).
API: RESTful endpoints in api/ (serializers.py, views.py, urls.py, permissions.py), secured with JWT.
Admin Interface: Django Unfold, configured in admin.py and unfold_admin.py.
External Integrations:
Stripe for payment processing.
Webhooks for dealer website synchronization.


Static/Media Files: Served via STATIC_ROOT/MEDIA_ROOT, with WhiteNoise for production.
Caching: Redis (production) or LocMemCache (development) for session management.

4.2 Data Flow

Customer Actions:
Register/login → Create CustomerProfile → Add vehicles → Book services → Apply promotions → Make payments.
Receive notifications → Submit reviews.


Dealer Actions:
Register/login → Submit verification documents → Create services/slots → Configure webhooks.
Accept/reject bookings → Process cash payments via virtual cards → Request payouts.


Admin Actions:
Verify dealers → Manage promotions → Monitor payments/payouts → View webhook logs.


Webhook Flow:
Booking/service/slot changes → Trigger WebhookEvent → Send to WebhookConfiguration.endpoint_url → Log in WebhookLog.


Payment Flow:
App booking → Stripe payment → Create Payment record.
Cash payment → Dealer uses VirtualCard → Create Payment record with payment_method='virtual_card'.
Payout request → Update DealerProfile.current_balance → Log in BalanceTransaction.



4.3 API Endpoints

/api/customer-profiles/: Manage customer profiles (CRUD, restricted to customers/admins).
/api/dealer-profiles/: Manage dealer profiles (CRUD, restricted to dealers/admins).
/api/vehicles/: Manage vehicles (CRUD, restricted to owners/admins).
/api/service-categories/: Manage service categories (CRUD, admin-only).
/api/services/: Manage services (CRUD, dealers/admins).
/api/service-availabilities/: Manage service availability (CRUD, dealers/admins).
/api/service-slots/: Manage service slots (CRUD, dealers/admins).
/api/promotions/: Manage promotions (CRUD, admin-only).
/api/bookings/: Manage bookings (CRUD, customers/dealers/admins).
/api/webhook-configurations/: Manage webhooks (CRUD, dealers/admins).
/api/webhook-events/: Manage webhook events (CRUD, dealers/admins).
/api/webhook-logs/: View webhook logs (read-only, admin-only).
/api/payments/: Manage payments (CRUD, admin-only).
/api/payout-requests/: Manage payout requests (CRUD, dealers/admins).
/api/virtual-cards/: Manage virtual cards (CRUD, dealers/admins).
/api/balance-transactions/: View balance transactions (read-only, dealers/admins).
/api/notifications/: View notifications (read-only, recipient-only).
/api/reviews/: Manage reviews (CRUD, customers/dealers/admins).
/api/dealer-verification-documents/: Manage verification documents (CRUD, dealers/admins).
/api/commission-history/: View commission history (read-only, dealers/admins).

5. Assumptions

Users have a UserProfile with user_type ('customer', 'dealer', 'admin') for role-based access.
Stripe is configured for payment processing, with API keys in environment variables.
Dealers may or may not have external websites; webhook integration is optional.
External bookings do not require payment records in the app but need financial tracking for dealer balances.
All sensitive data (e.g., bank details, virtual card numbers) is encrypted or securely handled by Stripe.

6. Risks and Mitigation

Risk: Unauthorized access to sensitive data (e.g., payments, virtual cards).
Mitigation: Use JWT authentication, role-based permissions, and secure settings (prod.py).


Risk: Webhook delivery failures to external dealer websites.
Mitigation: Implement retry logic (WebhookEvent.retry_count) and logging (WebhookLog).


Risk: Database performance issues with large datasets.
Mitigation: Use indexes on frequently queried fields and Redis caching in production.


Risk: Incorrect commission calculations for bookings.
Mitigation: Automate calculations via signals (update_booking_financials) and log in CommissionHistory.



7. Implementation Plan

Setup:
Configure Django project with


