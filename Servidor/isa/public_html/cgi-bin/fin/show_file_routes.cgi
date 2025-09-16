#!C:\perl\bin\perl.exe
##############################################################################
# Release : Luciano Salvoni
##############################################################################
use strict;
use lib qw(G:/Servidor/isa/modulos);


use Std::Config;
use Tango::Config;
use Cmp::Config;
use Ope::Config;
use Ope::Documento;
use utf8;
use File::Path;
use File::Copy;
use File::Basename;
use Time::HiRes qw(gettimeofday tv_interval sleep);

my $t0 = [gettimeofday];


my $conexionbd = Std::BD->conecto(); 

my $documentoaux 	= Ope::Documento->new($conexionbd->conexion());


my $moved_files = 0;

my @files = ('W74253','W109535','W120351','W142428','W155839','W159029','W160002','W160866','W162372','W166417','W166421','W166422','W167919','W170802','W170872','W176405','W181338','W183735','W183751','W184417','W185958','W185959','W185999','W186111','W186905','W186805','W186809','W187422','W189047','W7009297','W7009298','W189048','W189049','W189053','W189054','W189055','W189056','W189057','W189058','W189059','W189060','W189061','W189062','W189050','W189063','W189064','W189065','W189066','W189067','W189068','W189069','W189070','W189071','W189072','W189073','W189074','W189075','W189076','W189077','W189078','W189079','W189080','W189081','W189082','W189083','W189084','W189085','W189086','W189087','W189088','W189089','W189090','W189091','W189092','W189093','W189094','W189051','W189095','W189096','W189097','W189098','W189099','W189100','W189101','W189102','W189103','W189104','W189105','W189106','W189107','W189108','W189109','W189110','W189111','W7009299','W7009300','W7009301','W7009302','W7009303','W189052'); 
foreach my $file (@files) {
	

	my $filename = basename($file);

	my $ruta = $documentoaux->getImgRoute($filename, 1);
	##
	$ruta = 'E:/Servidor/isa/public_html/imagenes/ar/'.$ruta;
	
	if (!-e $ruta.$filename ){
		##move($file, $ruta.$filename) or next;
		$moved_files ++;
		print $ruta.$filename.".pdf<br>\n";
	}
	
}



print "Duration: ", tv_interval($t0), " seconds<br>\n";
##print "Files Moved: ".$moved_files." <br>\n";



1;