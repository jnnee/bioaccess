# BioAccess — Spring Boot Backend

## Tech Stack
- **Java 17+** with Spring Boot 3.2.12
- **Maven** build system
- **MySQL 8** database
- **Python inference service** (REST calls to `http://localhost:8081`)

## Commands

### Run Application
```bash
mvn spring-boot:run
```

### Database (Docker)
```bash
docker compose up -d mysql
```

### API Endpoints
- `GET http://localhost:8080/api/users`
- `POST http://localhost:8080/api/users` — JSON: `{ "username": "demo", "voiceEmbedding": [0.1,0.2], "faceEmbedding": null }`

## Architecture

### Main Packages
| Package | Purpose |
|---------|---------|
| `config/` | Properties classes, WebClient config |
| `enrollment/` | Enrollment jobs, workflow |
| `inference/` | Python inference client (voice/face embedding, batch score) |
| `matching/` | Gallery matching service |
| `media/` | Media artifacts, repository |
| `storage/` | Local file storage |
| `user/` | User CRUD |
| `verification/` | Verification sessions, workflow, video verification |
| `web/` | Page controller, exception handler |

### Key Configuration (application.yml)
- **Server**: port 8080
- **Database**: MySQL at `localhost:3306/bioaccess` (user: root, password: 123456)
- **Inference**: base-url `http://localhost:8081`, timeout 60s
- **Storage**: `${user.home}/bioaccess-storage`
- **Thresholds**: voice 0.18, face 0.35 cosine similarity

## Testing
- Test config: `src/test/resources/application-test.yml`
- Test framework: JUnit with H2 in-memory database
- Run: `mvn test`

## Notes
- Python inference service must be running for embedding/matching features to work
- Enrollment and verification are async workflows using `EnrollmentJob` entities
- Media artifacts stored locally, tracked in database