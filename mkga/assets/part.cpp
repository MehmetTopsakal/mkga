#include <KPluginFactory>
#include <KTextEditor/Document>
#include <QPluginLoader>
#include <QCoreApplication>
#include <QDir>
#include <QTemporaryFile>
#include <QStandardPaths>
#include <QMessageBox>
#include <memory>
class EditableFactory : public KPluginFactory {
 Q_OBJECT
 Q_INTERFACES(KPluginFactory)
 Q_PLUGIN_METADATA(IID KPluginFactory_iid FILE "kate.json")
 QObject *create(const char *iface,QWidget *w,QObject *p,const QVariantList &args,const QString &) override {
   static QPluginLoader loader("/usr/lib/x86_64-linux-gnu/qt5/plugins/kf5/parts/katepart.so");
   auto f=qobject_cast<KPluginFactory*>(loader.instance());
   if(!f) return nullptr;
   if(QCoreApplication::applicationFilePath()!="/usr/bin/konqueror" && !qstrcmp(iface,"KParts::ReadOnlyPart"))
     return f->create<KParts::ReadOnlyPart>(w,p,args);
   if(qstrcmp(iface,"KParts::ReadOnlyPart"))
     return f->create<KParts::ReadWritePart>(w,p,args);
   auto d=qobject_cast<KTextEditor::Document*>(f->create<KParts::ReadWritePart>(w,p,args));
   if(!d) return nullptr;
   auto pending=std::make_shared<QString>();
   auto update=[d,pending](){*pending=d->isModified()?d->text():QString();};
   connect(d,&KTextEditor::Document::textChanged,d,update);
   connect(d,&KTextEditor::Document::modifiedChanged,d,update);
   connect(d,&QObject::destroyed,[pending](){
     if(pending->isNull()) return;
     auto dir=QStandardPaths::writableLocation(QStandardPaths::AppLocalDataLocation)+"/recovery";
     QDir().mkpath(dir);
     QTemporaryFile out(dir+"/unsaved-XXXXXX.txt");
     auto bytes=pending->toUtf8();
     if(out.open() && out.write(bytes)==bytes.size() && out.flush()){
       out.setAutoRemove(false);
       QMessageBox::information(nullptr,"Konqueror","Unsaved text recovered in "+out.fileName());
     }
   });
   return d;
 }
};
#include "part.moc"
