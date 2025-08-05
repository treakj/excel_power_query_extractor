# Search Functionality

This section describes the search capabilities within the Excel Power Query Extractor documentation, helping you quickly find relevant information.

## Overview

The documentation website includes a powerful search feature powered by Sphinx's built-in search functionality. This allows you to search across all documentation pages, including guides, references, tutorials, and code examples.

## How to Use Search

1.  **Access the Search Bar**: The search bar is typically located in the top-left corner or sidebar of the documentation website.
2.  **Enter Keywords**: Type your search query into the search bar. You can use single words, phrases, or multiple keywords.
3.  **Press Enter or Click Search Icon**: Press `Enter` or click the search icon to initiate the search.
4.  **Review Results**: The search results page will display a list of relevant pages, with snippets highlighting where your keywords appear.

## Search Tips and Tricks

-   **Phrase Search**: Enclose a phrase in double quotes (e.g., `"Power Query M"`) to search for the exact phrase.
-   **Boolean Operators**:
    -   `AND`: (default) All keywords must be present (e.g., `security AND patterns`).
    -   `OR`: Any of the keywords can be present (e.g., `error OR exception`).
    -   `NOT`: Exclude a keyword (e.g., `excel NOT macro`).
-   **Wildcard Search**: Use an asterisk (`*`) as a wildcard to match partial words (e.g., `config*` will match "configuration", "configs", etc.).
-   **Case-Insensitive**: Search is generally case-insensitive.
-   **Prioritization**: Results are ranked by relevance, with exact matches and occurrences in headings typically appearing higher.

## Advanced Search Features

### Filtering Results

While the default Sphinx search doesn't offer explicit filtering categories (like "only show tutorials"), you can often refine your search by including section names in your query. For example:

-   `tutorial security` to find security-related tutorials.
-   `reference error codes` to find information about error codes in the reference section.

### Code Search

The search functionality indexes code blocks, allowing you to find specific code snippets, function names, or M language constructs.

-   Search for `Table.SelectRows` to find examples of this M function.
-   Search for `asyncio.run` to find Python code examples using `asyncio`.

## Troubleshooting Search Issues

### No Results Found

-   **Check Spelling**: Ensure your keywords are spelled correctly.
-   **Broaden Search**: Try fewer or more general keywords.
-   **Alternative Terms**: Use synonyms or related terms.
-   **Verify Content**: Confirm that the information you're looking for actually exists in the documentation.

### Irrelevant Results

-   **Refine Keywords**: Add more specific keywords to narrow down results.
-   **Use Phrase Search**: Use double quotes for exact phrases.
-   **Exclude Terms**: Use `NOT` to exclude irrelevant terms.

## Improving Search Experience

The documentation team continuously works to improve the search experience. If you have suggestions or encounter persistent issues, please provide feedback.

## Resources

-   [Sphinx Documentation - Search](https://www.sphinx-doc.org/en/master/usage/quickstart.html#search)
-   [Sphinx Search Syntax](https://www.sphinx-doc.org/en/master/usage/restructuredtext/roles.html#xref-role)