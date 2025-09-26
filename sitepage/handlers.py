
def on_sitpagecreatedwork_post_delete(**kwargs):

    sitepage_createdwork = kwargs.get('instance', None)
    sitepage_createdwork.createdwork.delete()


