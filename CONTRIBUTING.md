# Contributing to Scientific Paper PDF Summarizer

Thank you for your interest in contributing! This guide will help you get started.

## Getting Started

1. **Fork the repository**
2. **Clone your fork:**
   ```bash
   git clone https://github.com/YOUR-USERNAME/scientific-paper-pdf-summarizer.git
   cd scientific-paper-pdf-summarizer
   ```
3. **Set up development environment:**
   ```bash
   ./setup.sh
   source venv/bin/activate
   ```

## Development Workflow

### 1. Create a Branch
```bash
git checkout -b feature/your-feature-name
# or
git checkout -b fix/your-bug-fix
```

### 2. Make Your Changes
- Write clean, readable code
- Follow existing code style
- Add comments for complex logic
- Update documentation if needed

### 3. Test Your Changes
```bash
# Run tests
make test

# Run linting
make lint

# Format code
make format
```

### 4. Commit Your Changes
```bash
git add .
git commit -m "Brief description of changes"
```

**Commit Message Guidelines:**
- Use present tense ("Add feature" not "Added feature")
- Be descriptive but concise
- Reference issues if applicable (#123)

### 5. Push and Create PR
```bash
git push origin feature/your-feature-name
```
Then create a Pull Request on GitHub.

## Code Style

### Python
- Follow PEP 8
- Use black for formatting (line length: 100)
- Use flake8 for linting
- Add type hints where appropriate
- Write docstrings for functions/classes

**Example:**
```python
def process_document(pdf_path: str, chunk_size: int = 1000) -> List[Dict]:
    """
    Process a PDF document into chunks.
    
    Args:
        pdf_path: Path to the PDF file
        chunk_size: Target size for chunks in tokens
        
    Returns:
        List of document chunks with metadata
    """
    # Implementation
    pass
```

### Testing
- Write tests for new features
- Maintain or improve code coverage
- Use pytest for testing
- Mock external dependencies (Ollama, file I/O)

**Example:**
```python
def test_chunk_text():
    """Test text chunking functionality."""
    processor = PDFProcessor(chunk_size=100)
    chunks = processor.chunk_text("Test text", page_number=1)
    assert len(chunks) > 0
    assert all('text' in chunk for chunk in chunks)
```

## Project Structure

```
backend/
  - pdf_processor.py  # PDF processing logic
  - retriever.py      # Hybrid retrieval system
  - llm.py           # LLM integration
  - main.py          # FastAPI application

frontend/
  - app.py           # Streamlit UI

tests/
  - test_*.py        # Test files
```

## Areas for Contribution

### Features
- [ ] Support for more document formats (DOCX, TXT, HTML)
- [ ] Multi-language support
- [ ] Advanced citation formats (APA, MLA, etc.)
- [ ] Document comparison features
- [ ] Query templates/examples
- [ ] Batch processing
- [ ] PDF annotations/highlights
- [ ] Search history

### Improvements
- [ ] Better error handling
- [ ] Performance optimization
- [ ] UI/UX enhancements
- [ ] Additional tests
- [ ] Documentation improvements
- [ ] Accessibility features

### Bug Fixes
Check the Issues page for open bugs.

## Testing Guidelines

### Unit Tests
```bash
pytest tests/test_pdf_processor.py -v
```

### Integration Tests
```bash
pytest tests/ -v
```

### Manual Testing
1. Start the application
2. Upload a PDF
3. Query the document
4. Verify citations
5. Export conversation
6. Check error handling

## Documentation

### Code Documentation
- Add docstrings to all functions/classes
- Update inline comments for complex logic
- Keep docstrings up to date

### User Documentation
- Update README.md for new features
- Add examples to QUICKSTART.md
- Update DOCKER.md for container changes
- Add troubleshooting entries

## Pull Request Process

1. **Update Tests**: Add/update tests for your changes
2. **Run Checks**: Ensure all tests pass and code is linted
3. **Update Docs**: Update relevant documentation
4. **Describe Changes**: Write a clear PR description
5. **Link Issues**: Reference related issues
6. **Request Review**: Tag maintainers for review

### PR Template
```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Tests pass locally
- [ ] Added new tests
- [ ] Manual testing completed

## Checklist
- [ ] Code follows style guidelines
- [ ] Documentation updated
- [ ] No breaking changes
- [ ] Commit messages are clear
```

## Code Review

Reviewers will check:
- Code quality and style
- Test coverage
- Documentation
- Performance impact
- Security considerations

Be patient and responsive to feedback!

## Community Guidelines

- Be respectful and constructive
- Welcome newcomers
- Help others learn
- Share knowledge
- Give credit where due

## Getting Help

- **Questions**: Open a Discussion
- **Bugs**: Open an Issue
- **Features**: Open an Issue with proposal
- **Security**: Email maintainers privately

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

## Recognition

Contributors will be recognized in:
- README.md contributors section
- Release notes
- Project documentation

Thank you for contributing! 🎉
