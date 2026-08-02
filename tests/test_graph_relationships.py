def test_maneka_gandhi_links_to_ak_gopalan(neo4j_session):
    """The whole sample file is built around this relationship —
    it must exist for the pipeline to be considered working correctly."""
    result = neo4j_session.run(
        """
        MATCH (a {name: 'Maneka Gandhi v. Union of India'})
              -[r:RELATION]->(b {name: 'A.K. Gopalan v. State of Madras'})
        RETURN r.type
        """
    )
    record = result.single()
    assert record is not None, (
        "Expected edge between Maneka Gandhi v. Union of India and "
        "A.K. Gopalan v. State of Madras is missing"
    )


def test_no_duplicate_puttaswamy_node(neo4j_session):
    """'Puttaswamy' and 'Justice K.S. Puttaswamy v. Union of India' are the
    same case and should resolve to one canonical node."""
    result = neo4j_session.run(
        """
        MATCH (n:Entity)
        WHERE n.name IN ['Puttaswamy', 'Justice K.S. Puttaswamy v. Union of India']
        RETURN n.name
        """
    )
    names = [r["n.name"] for r in result]
    assert len(names) <= 1, (
        f"Expected one canonical Puttaswamy node, found duplicates: {names}"
    )


def test_minerva_mills_links_to_kesavananda(neo4j_session):
    """Minerva Mills should cite Kesavananda Bharati, not Puttaswamy."""
    result = neo4j_session.run(
        """
        MATCH (a)-[r:RELATION]->(b)
        WHERE a.name CONTAINS 'Minerva Mills'
          AND b.name CONTAINS 'Kesavananda'
        RETURN r.type
        """
    )
    assert result.single() is not None, (
        "Expected Minerva Mills -> Kesavananda Bharati relationship is missing"
    )