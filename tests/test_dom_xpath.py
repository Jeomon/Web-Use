from src.agent.dom.service import DOM


def test_doctype_is_not_counted_as_an_html_sibling():
    strings = ['#document', 'html', 'HTML', 'BODY', 'BUTTON']
    ax_tree = {'nodes': [{'backendDOMNodeId': 5, 'role': {'value': 'button'}, 'name': {'value': 'Send'}}]}
    snapshot = {
        'strings': strings,
        'documents': [{
            'nodes': {
                'nodeName': [0, 1, 2, 3, 4],
                'nodeType': [9, 10, 1, 1, 1],
                'parentIndex': [-1, 0, 0, 2, 3],
                'backendNodeId': [1, 2, 3, 4, 5],
                'attributes': [[], [], [], [], []],
                'nodeValue': [-1, -1, -1, -1, -1],
                'isClickable': {'index': [4]},
            },
            'layout': {
                'nodeIndex': [2, 3, 4],
                'bounds': [[0, 0, 800, 600], [0, 0, 800, 600], [10, 10, 100, 30]],
            },
        }],
    }

    interactive = DOM(session=None)._parse(snapshot, ax_tree, (800, 600), 1.0)[0]

    assert [n.xpath['element'] for n in interactive] == ['/html[1]/body[1]/button[1]']
