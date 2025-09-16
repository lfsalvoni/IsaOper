#!/usr/bin/perl 
##############################################################################
# Nombre Clase: 	MovimientoBancario
# Ubicación:		Fin
# Descripción: 		Administra movimientos bancarios
#
# Version:				1.00
# Fecha de Release:		06/2020
# Autor:				Luciano Salvoni
##############################################################################
package Fin::MovimientoBancario;
use strict;
use Std::Numero;
use Number::Format;
use Seg::Permisos;
use File::Copy;
use Mail::Sendmail;
use PDF::API2;
use utf8;
use Encode;
use Ope::Config;




my $conexionbd = Std::BD->conecto(); 
my $fechaaux = Std::Fecha->new();

sub new {
	my $class        	= shift;
	my $conexion     	= shift;
	my $id_mov_vta_input		= shift;	

	my $object = {};

	bless $object, $class;
	$object->setProperty( 'CONEXION', $conexion );

	return $object;
}



sub getProperty {
	my $object = shift;
	my $campo  = shift;

	return $object->{$campo};
}

sub setProperty {
	my $object = shift;
	my $campo  = shift;
	my $valor  = shift;
	$object->{$campo} = $valor;
	return $object->{$campo};
}


##recorro la tabla de interfaz de mov de vtas de tango y devuelvo los datos en un array
sub recInterfazMovVtas {

	my $object			= shift;
	my $id_sucursal		= shift;
	my $proceso			= shift;
	
	my $where = "and procesado = 0";
	
	if ($proceso){
		$where = "and procesado = 1 and asociado  = 0" ;
	}
	my $sucursal_aux= Ope::Sucursal->new($conexionbd->conexion(),$id_sucursal);
			
	my $tabla = $sucursal_aux->getProperty('nombre_db') . "." . $sucursal_aux->getProperty('schema_db') . ".";	
	#### Obtengo info de los movimientos de vta
    my $queryst = ""; 
    $queryst.="SELECT       CAST(id_proceso AS INT) AS id_proceso, 
    CAST(ncomp_in_v AS INT) AS ncomp_in_v ";
    $queryst.="FROM  ";
    $queryst.="	".$tabla ."interfaz_mov_vtas ";
    $queryst.="	WHERE 1 = 1 ".$where." ";
	
	$queryst.="	order by id_proceso ";

	$Std::Config::debugging_digikol->ShowOnDebug('Listado comprobantes a procesar : ' . $queryst . '  <br>');                         
	my $query	= Std::Query->new($object->{'CONEXION'});
	$query->querymultiple($queryst);

	return $query->getfilas(), $query->getcantfilas();

}

sub recInterfazRecTes {

	my $object			= shift;
	my $id_sucursal		= shift;
	

	my $sucursal_aux= Ope::Sucursal->new($conexionbd->conexion(),$id_sucursal);
			
	my $tabla = $sucursal_aux->getProperty('nombre_db') . "." . $sucursal_aux->getProperty('schema_db') . ".";	
	#### Obtengo info de los movimientos de vta
	#### en el where pregunto que la fecha de creacion sea menor a la resta de un minuto a la fecha actual
    my $queryst = ""; 
    $queryst.="SELECT   id_proceso, id_sba04, cod_comp, n_comp, fecha_creacion, procesado ";
    $queryst.="FROM  ";
    $queryst.="	".$tabla ."interfaz_rec_tes ";
    $queryst.="	WHERE 1 = 1 and digitalizado = 0 and fecha_creacion < DATEADD(MINUTE, -2, GETDATE()) ";
	
	$queryst.="	order by id_proceso ";

	$Std::Config::debugging_digikol->ShowOnDebug('Listado comprobantes a procesar : ' . $queryst . '  <br>');                         
	my $query	= Std::Query->new($object->{'CONEXION'});
	$query->querymultiple($queryst);

	return $query->getfilas(), $query->getcantfilas();

}
sub existeCodClasif {
	my $object     	= shift;
	my $id_sucursal	= shift;
	my $ncomp_in_v	= shift;

	
	my $result = ""; 
	my $destinatario = 'finance@isa-agents.com.ar';

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	
	 
	my $sucursal_aux= Ope::Sucursal->new($conexionbd->conexion(),$id_sucursal);
			
	my $tabla = $sucursal_aux->getProperty('nombre_db') . "." . $sucursal_aux->getProperty('schema_db') . ".";

	my $query_tango="";
	$query_tango.="SELECT   T_COMP, N_COMP, TCOMP_IN_V, FECHA_EMIS, COD_CLASIF, CA_973_IMAGENPDF   ";
	$query_tango.=" FROM ".$tabla.$Tango::Config::tablarecibos." r ";

	
	$query_tango.=" WHERE NCOMP_IN_V = " .$ncomp_in_v . " ";
	$Std::Config::debugging_digikol->ShowOnDebug('MovimientoBancario.pm --> getDatosMovVtaDET  consulta :  ' .  $query_tango. '  <br>');
	my $query_rec_tango = $query->queryrecord($query_tango);
	


	$object->setProperty('t_comp_tango', 	$query_rec_tango->{'T_COMP'} );             
	$object->setProperty('n_comp_tango', 	$query_rec_tango->{'N_COMP'} );             
	$object->setProperty('fecha_emis_tango',$query_rec_tango->{'FECHA_EMIS'} );             
	$object->setProperty('tcomp_in_v',		$query_rec_tango->{'TCOMP_IN_V'} );             
	$object->setProperty('cod_clasif',		$query_rec_tango->{'COD_CLASIF'} );             
	$object->setProperty('imagenpdf',		$query_rec_tango->{'CA_973_IMAGENPDF'} );             

	
		

	my $cod_clasif = $object->getProperty('cod_clasif');
	
	if ($object->getProperty('imagenpdf') eq ""){
		$result .= "No se ha ingresado el nombre de archivo del comprobante bancario al crear el recibo en tango. ";
	}

	if ($object->getProperty('cod_clasif') eq "0" or $object->getProperty('cod_clasif') eq ""){
		$result .= "No se ha ingresado el nro de operación al crear el recibo en tango. ";
	}
	
	if ($cod_clasif){
		my $query_isa = "";
		$query_isa.="SELECT   count(nro_ext_operacion) as cantidad ";
		$query_isa.=" FROM isa_operaciones_cab ";
		
		
		$query_isa.=" WHERE nro_ext_operacion = '" . $cod_clasif . "' ";
		
		$Std::Config::debugging_digikol->ShowOnDebug('MovimientoBancario.pm --> checkOpe  consulta :  ' .  $query_isa. '  <br>');
		my $query_rec_isa = $query->queryrecord($query_isa);
		
		if ($query_rec_isa->{'cantidad'} eq "0"){
			$result .= "La operación ".$cod_clasif." aún no se ha cargado en ISA. ";
			$destinatario = 'disbursements@isa-agents.com.ar'; 
			if ($id_sucursal eq '7' or $id_sucursal eq '10'){
				$destinatario = 'da@navijetagents.com.ar'; 
			}
		}
	}
	
	return $result, $destinatario;
}


##Genera el archivo de origen (movbancario + recibo) que luego sera movido a la carpeta de comprobantes
sub generarArchivoOrigen {
	
	my $object			= shift; 
	my $imagenpdf		= shift;
	my $id_sucursal		= shift;
	my $id_proceso		= shift;
	my $cod_clasif		= shift;
	
	my $dir_suc = "";
	

	if ($id_sucursal eq '1'){ 
	
		$dir_suc =  $Fin::Config::dirisa;
		
	}elsif($id_sucursal eq '7'){
		
		$dir_suc =  $Fin::Config::dirnavi;
		
	}elsif($id_sucursal eq '10'){
		
		$dir_suc =  $Fin::Config::dircusa;
		
	}
	

	##Se le pone esta codificacion para que no tenga problemas cuando vaya a leer el archivo al directorio de windows.
	my $mov_bancario_pdf = Encode::encode("ISO-8859-1", $Fin::Config::dirmovbcopdf.$dir_suc.$imagenpdf.".".$Fin::Config::ext_img);

	my $nombre_archivo_rec = $object->getProperty('t_comp_tango').$object->getProperty('n_comp_tango');
	
	my $arch_rec = $Fin::Config::dirtangopdf.$dir_suc.$nombre_archivo_rec."/".$nombre_archivo_rec.".".$Fin::Config::ext_img;
	
	my $result 		= "";
	my $arch_origen	= "";
	
	
	if (! -e $mov_bancario_pdf ){
	
		$result .= "No se ha encontrado el pdf del movimiento bancario. Por favor, revisar que el nombre de archivo ingresado en el campo imagenPDF en Tango (".$imagenpdf."), coincida con el nombre del archivo pdf. ";
	}

	if (! -e $arch_rec ){
		$result .= "No se ha encontrado el recibo de tango. ";
	}
	
	if (!$result){
		$arch_origen = mergePdf($arch_rec,$mov_bancario_pdf,$id_proceso,$cod_clasif);
	}
	
	return $arch_origen, $result ;
	
}


sub updateInterfazMovVtasOk {
	
	my $object			= shift; 
	my $id_proceso 		= shift;
	my $id_sucursal		= shift;
	my $arch_origen		= shift;
	my $cod_clasif		= shift;
	
	
 
	my $sucursal_aux= Ope::Sucursal->new($conexionbd->conexion(),$id_sucursal);
	my $tabla = $sucursal_aux->getProperty('nombre_db') . "." . $sucursal_aux->getProperty('schema_db') . ".";	

	my $query = Std::Query->new($object->{'CONEXION'});

	
	(my $archivo_destino, my $id_imagen) = getFileName($id_sucursal, $query);
	
	move($arch_origen, $archivo_destino) or die "Error al copiar el archivo: ".$archivo_destino.": $!";
		
	#### Asigna el id_empresa
	my $query_id_empresa = "";
	$query_id_empresa .=" SELECT id_empresa from isa_comprobantes.dbo.cmp_empresas where id_sucursal = '".$id_sucursal."'  ";
	my $id_empresa_rec = $query->queryrecord($query_id_empresa);
	my $id_empresa = $id_empresa_rec->{'id_empresa'};
	
	my $operacionaux = Ope::Operacion->new($object->{'CONEXION'});
	$operacionaux->getIdfromNroExterno($cod_clasif);

	$query->inittran(); 

	my $sucursal_aux= Ope::Sucursal->new($conexionbd->conexion(),$id_sucursal);
	my $tabla = $sucursal_aux->getProperty('nombre_db') . "." . $sucursal_aux->getProperty('schema_db') . ".";	
	

	my $query_stmt = "";
	$query_stmt = " INSERT INTO isa_comprobantes.dbo.cmp_comprobantes (id_empresa, cod_provee, provee_nombre, CUIT, tipo_comp, nro_comp, fecha_vto, fecha_recep, id_imagen)"; 
    $query_stmt .= " VALUES ( ";
	$query_stmt .= "  '" . $id_empresa  . "' ";
	$query_stmt .= ", '" . $Fin::Config::cod_provee_isa  . "' ";
	$query_stmt .= ", '" . $Fin::Config::provee_nombre_isa  . "' ";
	$query_stmt .= ", '" . $Fin::Config::cuit_isa  . "' ";
	$query_stmt .= ", '" . $object->getProperty('t_comp_tango'). "' ";
	$query_stmt .= ", '" . $object->getProperty('n_comp_tango'). "' ";
	$query_stmt .= ", '" . $object->getProperty('fecha_emis_tango')  . "' ";
	$query_stmt .= ", GETDATE() ";
	$query_stmt .= ", '" . $id_imagen  . "'); ";
	

	my $txt_errores .= $query->ejecutatran($query_stmt);


	my $query_stmt = "";
	$query_stmt = " INSERT INTO isa_comprobantes_aplicados (tcomp_in_v, t_comp, nro_comp, id_operacion, fecha_aplicacion, usuario_alta, id_imagen, id_sucursal)"; 
    $query_stmt .= " VALUES ( ";
	$query_stmt .= "  '" . $object->getProperty('tcomp_in_v')  . "' ";
	$query_stmt .= ", '" . $object->getProperty('t_comp_tango'). "' ";
	$query_stmt .= ", '" . $object->getProperty('n_comp_tango'). "' ";
	$query_stmt .= ", '" . $operacionaux->getProperty('id_operacion')  . "' ";
	$query_stmt .= ", GETDATE()  ";
	$query_stmt .= ", '" . $Fin::Config::user_interfaz  . "' ";
	$query_stmt .= ", '" . $id_imagen  . "' ";
	$query_stmt .= ", '" . $id_sucursal  . "'); ";
	

	my $txt_errores .= $query->ejecutatran($query_stmt);
	
	my $query_stmt = "";
	$query_stmt .= " UPDATE ".$tabla."interfaz_mov_vtas  ";
	$query_stmt .= "   SET  	 procesado	 =  '1',";
	$query_stmt .= "    	 	 asociado	 =  '1', ";
	$query_stmt .= "    	 	 fecha_procesado = GETDATE() ";

    $query_stmt .= " WHERE  id_proceso 		=  '".$id_proceso."'  and  id_sucursal =  '".$id_sucursal."' ";

	$Std::Config::debugging_digikol->ShowOnDebug('Update query interfaz: ' . $query_stmt . '  <br>'); 
	
	my $txt_errores .= $query->ejecutatran($query_stmt);
	
	
	if ($txt_errores){
		$query->rollbacktran();
	}else{
		$query->committran(); 
	}

	return $txt_errores; 
}

sub updateInterfazRecTesOk {
	
	my $object			= shift; 
	my $id_proceso 		= shift;
	my $id_sucursal		= shift;
	my $arch_origen		= shift;
	
	
 
	my $sucursal_aux= Ope::Sucursal->new($conexionbd->conexion(),$id_sucursal);
	my $tabla = $sucursal_aux->getProperty('nombre_db') . "." . $sucursal_aux->getProperty('schema_db') . ".";	

	my $query = Std::Query->new($object->{'CONEXION'});

	
	(my $archivo_destino, my $id_imagen) = getFileName($id_sucursal, $query);
	
	move($arch_origen, $archivo_destino) or die "Error al copiar el archivo: ".$archivo_destino.": $!";
		
	#### Asigna el id_empresa
	my $query_id_empresa = "";
	$query_id_empresa .=" SELECT id_empresa from isa_comprobantes.dbo.cmp_empresas where id_sucursal = '".$id_sucursal."'  ";
	my $id_empresa_rec = $query->queryrecord($query_id_empresa);
	my $id_empresa = $id_empresa_rec->{'id_empresa'};
	
	$query->inittran(); 

	my $sucursal_aux= Ope::Sucursal->new($conexionbd->conexion(),$id_sucursal);
	my $tabla = $sucursal_aux->getProperty('nombre_db') . "." . $sucursal_aux->getProperty('schema_db') . ".";	
	
	my $cod_provee;
	my $provee_nombre;
	my $cuit;
	
	if ($id_sucursal eq '1'){
		$cod_provee 	= $Fin::Config::cod_provee_isa;
		$provee_nombre 	= $Fin::Config::provee_nombre_isa;
		$cuit 			= $Fin::Config::cuit_isa;
	}elsif 	($id_sucursal eq '7'){
		$cod_provee 	= $Fin::Config::cod_provee_navi;
		$provee_nombre 	= $Fin::Config::provee_nombre_navi;
		$cuit 			= $Fin::Config::cuit_navi;
	}elsif 	($id_sucursal eq '10'){
		$cod_provee 	= $Fin::Config::cod_provee_cusa;
		$provee_nombre 	= $Fin::Config::provee_nombre_cusa;
		$cuit			= $Fin::Config::cuit_cusa;
	}
	
	my $query_stmt = "";
	$query_stmt = " INSERT INTO isa_comprobantes.dbo.cmp_comprobantes (id_empresa, cod_provee, provee_nombre, CUIT, tipo_comp, nro_comp, fecha_vto, fecha_recep, id_imagen)"; 
    $query_stmt .= " VALUES ( ";
	$query_stmt .= "  '" . $id_empresa  . "' ";
	$query_stmt .= ", '" . $cod_provee  . "' ";
	$query_stmt .= ", '" . $provee_nombre  . "' ";
	$query_stmt .= ", '" . $cuit  . "' ";
	$query_stmt .= ", '" . $object->getProperty('t_comp_tango'). "' ";
	$query_stmt .= ", '" . $object->getProperty('n_comp_tango'). "' ";
	$query_stmt .= ", '" . $object->getProperty('fecha_emis_tango')  . "' ";
	$query_stmt .= ", GETDATE() ";
	$query_stmt .= ", '" . $id_imagen  . "'); ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('insert query comprobante: ' . $query_stmt . '  <br>'); 

	my $txt_errores .= $query->ejecutatran($query_stmt);


	my $query_stmt = "";
	$query_stmt .= " UPDATE ".$tabla."interfaz_rec_tes  ";
	$query_stmt .= "   SET  	 procesado		 =  '1',";
	$query_stmt .= "    	 	 digitalizado	 =  '1', ";
	$query_stmt .= "    	 	 fecha_procesado = GETDATE() ";

    $query_stmt .= " WHERE  id_proceso 		=  '".$id_proceso."'  and  id_sucursal =  '".$id_sucursal."' ";

	$Std::Config::debugging_digikol->ShowOnDebug('Update query interfaz: ' . $query_stmt . '  <br>'); 
	
	my $txt_errores .= $query->ejecutatran($query_stmt);
	
	
	if ($txt_errores){
		$query->rollbacktran();
	}else{
		$query->committran(); 
	}

	return $txt_errores; 
}

sub updateInterfazResTesErr {

	my $object  	 = shift;
	my $id_proceso 	 = shift;
	my $id_sucursal	 = shift;
	my $id_sba04	 = shift;
	my $result		 = shift;
	my $procesado	 = shift;

	my $query       = Std::Query->new( $object->{'CONEXION'} );
	
	$query->inittran(); 
	
	if ($procesado eq '0'){

		my $query_stmt = "";
		$query_stmt = " INSERT INTO isa_rec_tes_logs (id_sucursal, id_sba04, id_proceso, mensaje_log)"; 
		$query_stmt .= " VALUES ( ";
		$query_stmt .= "  '" . $id_sucursal  . "' ";
		$query_stmt .= ",  '" . $id_sba04  . "' ";
		$query_stmt .= ",  '" . $id_proceso  . "' ";
		$query_stmt .= ",  '" . $result  . "' ) ";
	
		my $txt_errores .= $query->ejecutatran($query_stmt);
	
		$Std::Config::debugging_digikol->ShowOnDebug('insert query interfaz  logs : ' . $query_stmt . '  <br>'); 
	}
	
	my $sucursal_aux= Ope::Sucursal->new($conexionbd->conexion(),$id_sucursal);
	my $tabla = $sucursal_aux->getProperty('nombre_db') . "." . $sucursal_aux->getProperty('schema_db') . ".";	
	
	my $query_stmt = "";
	$query_stmt .= " UPDATE ".$tabla."interfaz_rec_tes  ";
	$query_stmt .= "   SET  	 procesado	 =  '1', ";
	$query_stmt .= "    	 	 fecha_procesado = GETDATE() ";
    $query_stmt .= " WHERE  id_proceso 		= '".$id_proceso."' and  id_sucursal =  '".$id_sucursal."' ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Update query interfaz  error : ' . $query_stmt . '  <br>'); 
	
	my $txt_errores .= $query->ejecutatran($query_stmt);
	
	
	
	if ($txt_errores){
		$query->rollbacktran();
	}else{
		$query->committran(); 
	}

	return $txt_errores; 

}

sub updateInterfazMovVtasErr {

	my $object  	 = shift;
	my $id_proceso 	 = shift;
	my $id_sucursal	 = shift;
	my $ncomp_in_v	 = shift;
	my $result		 = shift;
	my $destinatario = shift;

	my $query       = Std::Query->new( $object->{'CONEXION'} );
	
	$query->inittran(); 

	my $query_stmt = "";
	$query_stmt = " INSERT INTO isa_interfaz_logs (id_sucursal, ncomp_in_v, id_proceso, mensaje_log, destinatario)"; 
    $query_stmt .= " VALUES ( ";
	$query_stmt .= "  '" . $id_sucursal  . "' ";
	$query_stmt .= ",  '" . $ncomp_in_v  . "' ";
	$query_stmt .= ",  '" . $id_proceso  . "' ";
	$query_stmt .= ",  '" . $result  . "' ";
	$query_stmt .= ",  '" . $destinatario  . "'); ";
	

	my $txt_errores .= $query->ejecutatran($query_stmt);
	
	$Std::Config::debugging_digikol->ShowOnDebug('insert query interfaz  logs : ' . $query_stmt . '  <br>'); 

	my $sucursal_aux= Ope::Sucursal->new($conexionbd->conexion(),$id_sucursal);
	my $tabla = $sucursal_aux->getProperty('nombre_db') . "." . $sucursal_aux->getProperty('schema_db') . ".";	
	
	my $query_stmt = "";
	$query_stmt .= " UPDATE ".$tabla."interfaz_mov_vtas  ";
	$query_stmt .= "   SET  	 procesado	 =  '1', ";
	$query_stmt .= "    	 	 fecha_procesado = GETDATE() ";
    $query_stmt .= " WHERE  id_proceso 		= '".$id_proceso."' and  id_sucursal =  '".$id_sucursal."' ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Update query interfaz  error : ' . $query_stmt . '  <br>'); 
	
	my $txt_errores .= $query->ejecutatran($query_stmt);
	
	
	
	if ($txt_errores){
		$query->rollbacktran();
	}else{
		$query->committran(); 
	}

	return $txt_errores; 

}


sub updateInterfazRecTesErr {

	my $object  	 = shift;
	my $id_proceso 	 = shift;
	my $id_sucursal	 = shift;
	my $id_sba04	 = shift;
	my $result		 = shift;
	
	my $destinatario = 'finance@isa-agents.com.ar';

	my $query	= Std::Query->new( $object->{'CONEXION'} );
	
	$query->inittran(); 

	my $query_stmt = "";
	$query_stmt = " INSERT INTO isa_rec_tes_logs (id_sucursal, id_sba04, id_proceso, mensaje_log, destinatario)"; 
    $query_stmt .= " VALUES ( ";
	$query_stmt .= "  '" . $id_sucursal  . "' ";
	$query_stmt .= ",  '" . $id_sba04  . "' ";
	$query_stmt .= ",  '" . $id_proceso  . "' ";
	$query_stmt .= ",  '" . $result  . "' ";
	$query_stmt .= ",  '" . $destinatario  . "'); ";
	

	my $txt_errores .= $query->ejecutatran($query_stmt);
	
	$Std::Config::debugging_digikol->ShowOnDebug('insert query interfaz  logs : ' . $query_stmt . '  <br>'); 

	my $sucursal_aux= Ope::Sucursal->new($conexionbd->conexion(),$id_sucursal);
	my $tabla = $sucursal_aux->getProperty('nombre_db') . "." . $sucursal_aux->getProperty('schema_db') . ".";	
	
	my $query_stmt = "";
	$query_stmt .= " UPDATE ".$tabla."interfaz_rec_tes  ";
	$query_stmt .= "   SET  	 procesado	 =  '1', ";
	$query_stmt .= "    	 	 fecha_procesado = GETDATE() ";
    $query_stmt .= " WHERE  id_proceso 		= '".$id_proceso."' and  id_sucursal =  '".$id_sucursal."' ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Update query interfaz rec tes error : ' . $query_stmt . '  <br>'); 
	
	my $txt_errores .= $query->ejecutatran($query_stmt);
	
	
	
	if ($txt_errores){
		$query->rollbacktran();
	}else{
		$query->committran(); 
	}

	return $txt_errores; 

}

sub envioLogError {

	my $object			= shift;
	my $id_sucursal		= shift;
	my $nombre_sucursal	= shift;
	
	my $sucursal_aux= Ope::Sucursal->new($conexionbd->conexion(),$id_sucursal);
	my $tabla = $sucursal_aux->getProperty('nombre_db') . "." . $sucursal_aux->getProperty('schema_db') . ".";	
		
	my $txt_errores = "";
	
	my $queryst_mails = "select destinatario from isa_interfaz_logs where enviado = 0 group by destinatario",
	my $query_mail	= Std::Query->new($object->{'CONEXION'});
	$query_mail->querymultiple($queryst_mails);

	my $arreglo_mail = $query_mail->getfilas();
	my $cant_mail 	 = $query_mail->getcantfilas();
	
	if ($cant_mail){	
		for (my $x_mail=0; $x_mail<$cant_mail; $x_mail++)
		{
		
	
			#### Obtengo info de los movimientos de vta
			my $queryst = "";
			$queryst.="SELECT  l.mensaje_log, r.n_comp, r.t_comp  ";
			$queryst.="FROM  ";
			$queryst.="	isa_interfaz_logs l ";
			$queryst.="	join ".$tabla.$Tango::Config::tablarecibos." r on r.ncomp_in_v = l.ncomp_in_v";
			
			
			
			$queryst.="	WHERE  l.enviado = 0 and destinatario = '".$arreglo_mail->[$x_mail]{'destinatario'}."' ";
				
			$queryst.="	order by id_proceso ";
		
			$Std::Config::debugging_digikol->ShowOnDebug('Listado comprobantes a procesar : ' . $queryst . '  <br>');                         
			my $query	= Std::Query->new($object->{'CONEXION'});
			$query->querymultiple($queryst);
		
			my $arreglo = $query->getfilas();
			my $cant 	 = $query->getcantfilas();
			
			my $mail_receivable = 'receivable@isa-agents.com.ar';
			
			if ($id_sucursal eq '7' or $id_sucursal eq '10'){
				$mail_receivable = 'receivable@navijetagents.com.ar';
			}
			if ($cant){
				
				my $mail_cc; 
				if ($arreglo_mail->[$x_mail]{'destinatario'} eq 'finance@isa-agents.com.ar'){
					$mail_cc = 'desarrolloisa@isa-agents.com.ar, ';
				}else{
					$mail_cc = 'lsalvoni@isa-agents.com.ar, ';
				}
			
				my %mail = (
					from => 'finance@isa-agents.com.ar',
					##to => 'lsalvoni@isa-agents.com.ar',
					to => $arreglo_mail->[$x_mail]{'destinatario'},
					cc => $mail_cc . $mail_receivable . '',
					###from => 'mmq@digikol.com.ar',
					###to => 'mmq@digikol.com.ar',
					subject => $nombre_sucursal. ' - Error al asociar comprobante de tango:  ',
				);
			
				my $message = "\nEstimado, los siguientes comprobantes de tango no han podido aplicarse en ISA, a continuación, se detallan los errores:   \n" ;
				
					for (my $x=0; $x<$cant; $x++)
					{
				
						$message .= "\n Comprobante: " . $arreglo->[$x]{'t_comp'}.$arreglo->[$x]{'n_comp'}. ". Errores: " . $arreglo->[$x]{'mensaje_log'} . "  \n"  ;
								
					}
					
	  
$mail{body} = <<END_OF_BODY;
$message
$mail{body}
END_OF_BODY
##server nuevo: isauy-ex01.isa-agents.com.ar
##server viejo: isaglobal-ex01.isa-agents.com.ar
$mail{Smtp} = '10.32.2.4';
sendmail(%mail) || print "Error: $Mail::Sendmail::error\n";



			my $txtconsulta = "";
			$txtconsulta .= " UPDATE isa_interfaz_logs ";
			$txtconsulta .= "   SET  enviado				 =  1 ";
			
			$txtconsulta.="	WHERE  enviado = 0 and destinatario = '".$arreglo_mail->[$x_mail]{'destinatario'}."' ";
		
			$Std::Config::debugging_digikol->ShowOnDebug('Update isa_interfaz_logs : ' . $txtconsulta . '  <br>'); 
			
			$txt_errores = $query->ejecuta($txtconsulta);
				
			}
		
		} 	
	
	}
	
	return $txt_errores;
}



sub envioLogRecTesError {

	my $object			= shift;
	my $id_sucursal		= shift;
	my $nombre_sucursal	= shift;
	
	my $sucursal_aux= Ope::Sucursal->new($conexionbd->conexion(),$id_sucursal);
	my $tabla = $sucursal_aux->getProperty('nombre_db') . "." . $sucursal_aux->getProperty('schema_db') . ".";	
		
	my $txt_errores = "";
	
	#### Obtengo info de los movimientos de vta
	my $queryst = "";
	$queryst.="SELECT  l.mensaje_log, r.cod_comp, r.n_comp  ";
	$queryst.="FROM  ";
	$queryst.="	isa_rec_tes_logs l ";
	$queryst.="	join ".$tabla."interfaz_rec_tes r on r.id_proceso = l.id_proceso ";
	
	
	
	$queryst.="	WHERE  l.enviado = 0 ";
		
	$queryst.="	order by l.id_proceso ";

	$Std::Config::debugging_digikol->ShowOnDebug('Listado comprobantes a procesar : ' . $queryst . '  <br>');                         
	my $query	= Std::Query->new($object->{'CONEXION'});
	$query->querymultiple($queryst);

	my $arreglo  = $query->getfilas();
	my $cant 	 = $query->getcantfilas();
	
	if ($cant){
	
		my %mail = (
			from => 'finance@isa-agents.com.ar',
			##to => 'lsalvoni@isa-agents.com.ar',
			to => 'finance@isa-agents.com.ar',##$arreglo_mail->[$x_mail]{'destinatario'},
			cc => 'desarrolloisa@isa-agents.com.ar',
			###from => 'mmq@digikol.com.ar',
			###to => 'mmq@digikol.com.ar',
			subject => $nombre_sucursal. ' - Error al digitalizar recibos:  ',
		);
	
		my $message = "\nEstimado, los siguientes comprobantes no han podido digitalizarse:   \n" ;
		
			for (my $x=0; $x<$cant; $x++)
			{
		
				$message .= "\nComprobante: " . $arreglo->[$x]{'cod_comp'}.$arreglo->[$x]{'n_comp'}. ". Errores: " . $arreglo->[$x]{'mensaje_log'} . "  \n"  ;
						
			}
					
	  
$mail{body} = <<END_OF_BODY;
$message
$mail{body}
END_OF_BODY
##server nuevo: isauy-ex01.isa-agents.com.ar
##server viejo: isaglobal-ex01.isa-agents.com.ar
$mail{Smtp} = '10.32.2.4';
sendmail(%mail) || print "Error: $Mail::Sendmail::error\n";



			my $txtconsulta = "";
			$txtconsulta .= " UPDATE isa_rec_tes_logs ";
			$txtconsulta .= "   SET  enviado				 =  1 ";
			
			$txtconsulta.="	WHERE  enviado = 0 ";
		
			$Std::Config::debugging_digikol->ShowOnDebug('Update isa_rec_tes_logs : ' . $txtconsulta . '  <br>'); 
			
			$txt_errores = $query->ejecuta($txtconsulta);
				
			}
		

	
	return $txt_errores;
}

##Para obtener el siguiente id_imagen de la secuencia que no exista en la carpeta de comprobantes.
sub getFileName{

	my $id_sucursal		= shift;
	my $query			= shift;
	
	
	#### Asigna el id_imagen
	my $query_imagen = "";
	$query_imagen .=" SELECT NEXT VALUE FOR isa_comprobantes.dbo.ID_IMAGEN_ESCANEADA as id_imagen ";
	my $id_imagen_rec = $query->queryrecord($query_imagen);
	my $id_imagen = "D".$id_imagen_rec->{'id_imagen'};

	my $new_path = Ope::Documento->getImgRoute($id_imagen);
	my $dir_pais = $Ope::Config::dir_ar;
	
	##Agrego la ruta asi porque con ../../ que tomaba como directorio raiz del config fallaba la tarea programada
	my $file_name = $Std::Config::unidad_disco."/Servidor/isa/public_html/imagenes/" . $dir_pais . "/". $new_path . $id_imagen . "." . $Cmp::Config::ext_img ;
	
	if ( -e $file_name ){
		getFileName($id_sucursal, $query);
	}else{
		return $file_name, $id_imagen ;
	}		
	
	

}

##recorro la tabla de sucursales y devuelvo los datos en un array
sub getSucursales {

	my $object			= shift;
	
	#### Obtengo las sucursales
    my $queryst = ""; 
    $queryst.="SELECT   *";
    $queryst.="FROM  ";
    $queryst.="	isa_sucursales ";
    $queryst.="	WHERE 1 = 1 and habilita = 'S'  and id_sucursal in (1,7,10) ";
	
	$queryst.="	order by id_sucursal ";

	$Std::Config::debugging_digikol->ShowOnDebug('Listado de sucursales : ' . $queryst . '  <br>');                         
	my $query	= Std::Query->new($object->{'CONEXION'});
	$query->querymultiple($queryst);

	return $query->getfilas(), $query->getcantfilas();

}


 
##para mergear 2 o mmass pdf
sub mergePdf {
	# files to merge
	my $nombre_archivo_rec = shift;
	my $mov_bancario_pdf   = shift;
	my $id_proceso		   = shift;
	my $cod_clasif		   = shift;

	my $archivo_unificado  = $Fin::Config::dirmovbcopdf.$id_proceso."_".$cod_clasif.".".$Fin::Config::ext_img;

	
	my @input_files = (
		$nombre_archivo_rec,
		$mov_bancario_pdf, 
		);
	my $output_file = $archivo_unificado;
	 
	# the output file
	my $output_pdf = PDF::API2->new(-file => $output_file);
	
	foreach my $input_file (@input_files) {
		my $input_pdf = PDF::API2->open($input_file);
		my @numpages = (1..$input_pdf->pages());
		foreach my $numpage (@numpages) {
			# add page number $numpage from $input_file to the end of 
			# the file $output_file
			$output_pdf->importpage($input_pdf,$numpage,0);        
		}
	}
	
	$output_pdf->save();
	
	return $archivo_unificado;
	
}



##para "pegar" un pdf arriba de otro
sub overlayPdf {
	my $plantilla 	= shift;
	my $rec_pdf 	= shift;
	my $nombre_pdf	= shift;
	my $id_proceso	= shift;


	my $pdf = PDF::API2->new();
	my $page = $pdf->page();  
	my $gfx = $page->gfx();
	
	# Agarramos la primer y única página de la plantilla
	my $archivo_1 = PDF::API2->open($plantilla);
	my $xo = $pdf->importPageIntoForm($archivo_1, 1);
	# Lo pego a la primer pagina del nuevo pdf
	$gfx->formimage($xo, 10, -30, 1);
	# Agarramos la primer y única página del recibo
	my $archivo_2 = PDF::API2->open($rec_pdf);
	my $xo = $pdf->importPageIntoForm($archivo_2, 0.8);
	# Lo pego a la primer pagina del nuevo pdf
	$gfx->formimage($xo, 50, 0, 1);
	
	my $archivo_unificado  = $Fin::Config::dir_procesados.$id_proceso."_".$nombre_pdf.".".$Fin::Config::ext_img;

	
	
	$pdf->saveas($archivo_unificado);
	
	return $archivo_unificado;
	
}

##Toma el archivo PDF del comprobante y lo pega sobre el pdf del diseño
sub aplicarPlantillaPdf {
	
	my $object			= shift; 
	my $id_sucursal		= shift;
	my $id_proceso		= shift;
	
	my $dir_suc = "";
	my $arch_origen;

	if ($id_sucursal eq '1'){ 
	
		$dir_suc =  $Fin::Config::dirisa;
		
	}elsif($id_sucursal eq '7'){
		
		$dir_suc =  $Fin::Config::dirnavi;
		
	}elsif($id_sucursal eq '10'){
		
		$dir_suc =  $Fin::Config::dircusa;
		
	}
	
	
	my $nombre_pdf = $object->getProperty('n_comp_tango');
	

	##Se le pone esta codificacion para que no tenga problemas cuando vaya a leer el archivo al directorio de windows.
	my $rec_pdf = Encode::encode("ISO-8859-1", $Fin::Config::dir_rec_tes.$dir_suc.$nombre_pdf.".".$Fin::Config::ext_img);

	
	my $plantilla = $Fin::Config::dir_plantillas.$dir_suc."plantilla.".$Fin::Config::ext_img;
	
	my $result 			= "";
	my $archivo_final	= "";
	
	if (! -e $rec_pdf ){
	
		$result .= "No se ha encontrado el pdf del recibo. Por favor, revisar que el archivo Pdf se encuentre en el directorio indicado con el nro de comprobante como nombre. ";
	}

	if (! -e $plantilla ){
		$result .= "No se ha encontrado el pdf de la planilla. ";
	}
	
	if (!$result){
		$arch_origen = overlayPdf($plantilla,$rec_pdf,$nombre_pdf,$id_proceso);
	}
	
	return $arch_origen, $result ;
	
}


sub checkComprobanteExist() 
{
	my $object		= shift;
	my $tipo_comp	= shift;
	my $nro_comp	= shift;
	my $id_sucursal = shift;
	
	
	my $cod_provee;
	
	if 		($id_sucursal eq '1'){
		$cod_provee = $Fin::Config::cod_provee_isa;
	}elsif 	($id_sucursal eq '7'){
		$cod_provee = $Fin::Config::cod_provee_navi;
	}elsif 	($id_sucursal eq '10'){
		$cod_provee = $Fin::Config::cod_provee_cusa;
	}
	
	
    my $queryst	="";
	my $query   = Std::Query->new( $object->{'CONEXION'} );
	
	$queryst.="SELECT 'Y' existe ";
	$queryst.=" FROM cmp_comprobantes ";
	$queryst.=" WHERE tipo_comp	 = 		'" . $object->getProperty('t_comp_tango') . "' ";
	$queryst.="   AND nro_comp 	     = 	'" . $object->getProperty('n_comp_tango') . "' ";
	$queryst.="   AND cod_provee     = '"  . $cod_provee . "' ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Existe esta comprobante ??? : ' . $queryst . " --- "  . '<br>');
	my $existe_rec = $query->queryrecord($queryst);
	
	my $result;
	
	if ($existe_rec){
		$result = "El recibo ya se encuentra cargado en la base de comprobantes. ";		
	}
	return $result;
	
}
1;
